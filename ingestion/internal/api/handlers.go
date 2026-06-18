package api

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/middleware"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/models"
	"github.com/tabishmalik/ai-assisted-detective/ingestion/internal/worker"
)

type Router struct {
	pool        *worker.Pool
	rateLimiter *middleware.RateLimiter
}

func SetupRouter(pool *worker.Pool, isDebug bool) *gin.Engine {
	if !isDebug {
		gin.SetMode(gin.ReleaseMode)
	}

	r := gin.Default()
	router := &Router{
		pool:        pool,
		rateLimiter: middleware.NewRateLimiter(),
	}

	r.GET("/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"status": "ok"})
	})

	v1 := r.Group("/v1")
	{
		v1.POST("/logs", router.HandleLogs)
	}

	return r
}

func (r *Router) HandleLogs(c *gin.Context) {
	var entry models.LogEntry
	if err := c.ShouldBindJSON(&entry); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	if !r.rateLimiter.Allow(entry.Service) {
		c.JSON(http.StatusTooManyRequests, gin.H{"error": "rate limit exceeded for service " + entry.Service})
		return
	}

	if success := r.pool.Enqueue(entry); success {
		c.JSON(http.StatusAccepted, gin.H{"status": "accepted", "trace_id": entry.TraceID})
	} else {
		c.JSON(http.StatusServiceUnavailable, gin.H{"error": "internal queue full, try again later"})
	}
}
