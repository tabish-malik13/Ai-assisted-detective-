package middleware

import (
	"sync"

	"golang.org/x/time/rate"
)

type RateLimiter struct {
	limiters map[string]*rate.Limiter
	mutex    sync.RWMutex
}

func NewRateLimiter() *RateLimiter {
	return &RateLimiter{
		limiters: make(map[string]*rate.Limiter),
	}
}

func (rl *RateLimiter) Allow(service string) bool {
	rl.mutex.RLock()
	limiter, exists := rl.limiters[service]
	rl.mutex.RUnlock()

	if exists {
		return limiter.Allow()
	}

	rl.mutex.Lock()
	defer rl.mutex.Unlock()

	if limiter, exists := rl.limiters[service]; exists {
		return limiter.Allow()
	}

	newLimiter := rate.NewLimiter(rate.Limit(100), 200)
	rl.limiters[service] = newLimiter
	return newLimiter.Allow()
}
