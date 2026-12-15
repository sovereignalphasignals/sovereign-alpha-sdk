# Ruby consumer for Sovereign Alpha Signals — x402 on Base.
# Run: ruby ruby_consumer.rb [base-url]
# Paid: TX_HASH=0x... ruby ruby_consumer.rb [base-url]
require 'net/http'
require 'uri'
require 'json'

base = (ARGV[0] || 'http://127.0.0.1:4005').chomp('/')
uri = URI(base + '/api/signals')
res = Net::HTTP.get_response(uri)
puts "preview status: #{res.code}"
puts JSON.parse(res.body)['signals'].inspect

tx = ENV['TX_HASH']
if tx.nil? || tx.empty?
  puts 'TX_HASH not set: skipping paid call (free preview above is the integration test).'
  puts 'Pay 0.10 USDC on Base to 0xAF31a4438A5E228e9B22Df9cF9fa2872F6769c53, then re-run with TX_HASH=0x...'
  exit 0
end

uri = URI(base + '/api/signals/full')
req = Net::HTTP::Get.new(uri)
req['x-payment'] = JSON.generate({ txHash: tx })
res = Net::HTTP.start(uri.hostname, uri.port, use_ssl: uri.scheme == 'https') { |h| h.request(req) }
puts "full status: #{res.code}"
puts res.body
