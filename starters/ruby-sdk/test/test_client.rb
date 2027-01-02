# frozen_string_literal: true

require "minitest/autorun"
require "socket"
require "json"
require_relative "../lib/suprsonic"

class SuprsonicClientTest < Minitest::Test
  def setup
    @server = TCPServer.new("127.0.0.1", 0)
    @port = @server.addr[1]
    @requests = []
    @running = true
    @thread = Thread.new do
      while @running
        begin
          sock = @server.accept_nonblock
        rescue IO::WaitReadable, Errno::EAGAIN
          IO.select([@server], nil, nil, 0.05) rescue break
          next
        rescue IOError, Errno::EBADF
          break
        end
        begin
          req_line = sock.gets
          next unless req_line
          _method, path, _ver = req_line.split(" ", 3)
          headers = {}
          while (line = sock.gets) && line.strip != ""
            k, v = line.split(":", 2)
            headers[k.downcase.strip] = v.strip if k && v
          end
          len = headers["content-length"].to_i
          body = len > 0 ? sock.read(len) : ""
          @requests << { path: path, auth: headers["authorization"], body: body.empty? ? {} : JSON.parse(body) }

          if path == "/v1/search"
            payload = JSON.generate({ success: true, data: { organic_results: [{ url: "https://rubyonrails.org" }] } })
            sock.write("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: #{payload.bytesize}\r\nConnection: close\r\n\r\n#{payload}")
          elsif path == "/v1/scrape"
            payload = JSON.generate({
              success: false,
              error: {
                title: "Insufficient Suprsonic API credits",
                detail: "This call needs 2 credits and you have 0.",
                payment_url: "https://suprsonic.ai/app/api?buy_pack=starter_500&sent_by=api_402"
              }
            })
            sock.write("HTTP/1.1 402 Payment Required\r\nContent-Type: application/json\r\nContent-Length: #{payload.bytesize}\r\nConnection: close\r\n\r\n#{payload}")
          elsif path.start_with?("/v1/usage")
            payload = JSON.generate({ success: true, data: { totals: { calls: 12, failed_credits_charged: 0 } } })
            sock.write("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: #{payload.bytesize}\r\nConnection: close\r\n\r\n#{payload}")
          else
            payload = JSON.generate({ success: false, error: { detail: "Not found" } })
            sock.write("HTTP/1.1 404 Not Found\r\nContent-Type: application/json\r\nContent-Length: #{payload.bytesize}\r\nConnection: close\r\n\r\n#{payload}")
          end
        ensure
          sock.close rescue nil
        end
      end
    end
  end

  def teardown
    @running = false
    @server.close rescue nil
    @thread.join(2)
  end

  def test_search_sends_bearer_and_returns_data
    client = Suprsonic::Client.new(api_key: "omk_test_123", base_url: "http://127.0.0.1:#{@port}")
    data = client.search("rails agents")
    assert_equal "https://rubyonrails.org", data["organic_results"].first["url"]
    assert_equal "Bearer omk_test_123", @requests.first[:auth]
    assert_equal "rails agents", @requests.first[:body]["query"]
  end

  def test_billing_error_surfaces_payment_url
    client = Suprsonic::Client.new(api_key: "omk_test_123", base_url: "http://127.0.0.1:#{@port}")
    err = assert_raises(Suprsonic::BillingError) { client.scrape("https://example.com") }
    assert_equal 402, err.status
    assert_equal "https://suprsonic.ai/app/api?buy_pack=starter_500&sent_by=api_402", err.payment_url
    assert_includes err.message, "starter_500"
  end

  def test_usage_zero_credit_endpoint
    client = Suprsonic::Client.new(api_key: "omk_test_123", base_url: "http://127.0.0.1:#{@port}")
    data = client.usage(days: 7)
    assert_equal 0, data["totals"]["failed_credits_charged"]
  end

  def test_missing_key_raises_authentication_error
    client = Suprsonic::Client.new(api_key: "", base_url: "http://127.0.0.1:#{@port}")
    assert_raises(Suprsonic::AuthenticationError) { client.search("x") }
  end
end
