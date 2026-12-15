// Go consumer for Sovereign Alpha Signals — x402 on Base.
// Free preview first, then paid full feed only when you pass a tx hash.
//
// Run:  go run go_consumer.go https://confirmed-arabic-throws-leu.trycloudflare.com
// Paid: TX_HASH=0x... go run go_consumer.go <base-url>
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

func mustJSON(body io.Reader) map[string]any {
	defer body.Close()
	var v map[string]any
	if err := json.NewDecoder(body).Decode(&v); err != nil {
		panic(err)
	}
	return v
}

func main() {
	base := "http://127.0.0.1:4005"
	if len(os.Args) > 1 {
		base = os.Args[1]
	}
	client := &http.Client{Timeout: 20 * time.Second}

	// 1) Free preview — no payment
	resp, err := client.Get(base + "/api/signals")
	if err != nil { panic(err) }
	fmt.Println("preview status:", resp.StatusCode)
	fmt.Println(mustJSON(resp.Body)["signals"])

	// 2) Paid full feed — requires USDC payment on Base to payTo, then retry with x-payment header
	tx := os.Getenv("TX_HASH")
	if tx == "" {
		fmt.Println("TX_HASH not set: skipping paid call (free preview above is the integration test).")
		fmt.Println("Pay 0.10 USDC on Base to 0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53, then re-run with TX_HASH=0x...")
		return
	}
	req, _ := http.NewRequest("GET", base+"/api/signals/full", nil)
	req.Header.Set("x-payment", fmt.Sprintf(`{"txHash":%q}`, tx))
	resp, err = client.Do(req)
	if err != nil { panic(err) }
	fmt.Println("full status:", resp.StatusCode)
	fmt.Println(mustJSON(resp.Body))
}
