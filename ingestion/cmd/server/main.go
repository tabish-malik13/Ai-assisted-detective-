package main

import (
	"context"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/api"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/config"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/kafka"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/worker"
)

func main() {
	cfg := config.LoadConfig()

	producer := kafka.NewProducer(cfg.KafkaBroker)
	defer producer.Close()

	pool := worker.NewPool(cfg.WorkerCount, producer)
	router := api.SetupRouter(pool, cfg.Debug)

	srv := &http.Server{
		Addr:    cfg.Port,
		Handler: router,
	}

	go func() {
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("listen: %s\n", err)
		}
	}()
	log.Printf("Ingestion edge started on %s", cfg.Port)

	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit
	log.Println("Shutting down server...")

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := srv.Shutdown(ctx); err != nil {
		log.Fatal("Server forced to shutdown:", err)
	}
	log.Println("Server exiting")
}
