// Command server runs the rewards API on :8081 with one demo member (M-1001).
package main

import (
	"log"
	"net/http"
	"os"

	"github.com/lakeside/rewards/internal/api"
	"github.com/lakeside/rewards/internal/rewards"
)

func main() {
	clock := rewards.SystemClock{}
	svc := rewards.NewService(rewards.NewStore(), clock)
	if _, err := svc.CreateMember(rewards.Member{ID: "M-1001", Name: "Jordan Lee"}); err != nil {
		log.Fatal(err)
	}
	today := rewards.Day(clock.Now())
	demo := []rewards.Purchase{
		{ID: "P-1", AmountCents: 4_250, Category: "dining", Date: today.AddDate(0, -13, 0).Format("2006-01-02")},
		{ID: "P-2", AmountCents: 120_000, Category: "travel", Date: today.AddDate(0, -2, 0).Format("2006-01-02")},
		{ID: "P-3", AmountCents: 8_430, Category: "groceries", Date: today.AddDate(0, 0, -3).Format("2006-01-02")},
	}
	for _, p := range demo {
		if _, err := svc.Earn("M-1001", p); err != nil {
			log.Fatal(err)
		}
	}
	addr := ":8081"
	if port := os.Getenv("PORT"); port != "" {
		addr = ":" + port
	}
	log.Printf("rewards API on http://localhost%s", addr)
	log.Fatal(http.ListenAndServe(addr, api.New(svc)))
}
