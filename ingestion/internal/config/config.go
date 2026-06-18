package config

import "os"

type Config struct {
	KafkaBroker string
	WorkerCount int
	Port        string
	Debug       bool
}

func LoadConfig() Config {
	broker := os.Getenv("KAFKA_BROKER")
	if broker == "" {
		broker = "localhost:9092"
	}

	debug := os.Getenv("DEBUG") != ""

	return Config{
		KafkaBroker: broker,
		WorkerCount: 20,
		Port:        ":8080",
		Debug:       debug,
	}
}
