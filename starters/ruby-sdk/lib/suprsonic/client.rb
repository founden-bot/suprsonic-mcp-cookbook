# frozen_string_literal: true

require "json"
require "net/http"
require "uri"
require_relative "version"
require_relative "errors"

module Suprsonic
  class Client
    DEFAULT_BASE_URL = "https://suprsonic.ai"

    attr_reader :base_url, :timeout

    def initialize(api_key: ENV["SUPRSONIC_API_KEY"], base_url: DEFAULT_BASE_URL, timeout: 60)
      @api_key = api_key.to_s.strip
      @base_url = base_url.to_s.sub(%r{/+$}, "")
      @timeout = timeout
    end

    def search(query, mode: "fast", **params)
      post("/v1/search", { query: query, mode: mode }.merge(params))
    end

    def scrape(url, output: "markdown", **params)
      post("/v1/scrape", { url: url, output: output }.merge(params))
    end

    def screenshot(url, **params)
      post("/v1/screenshots/capture", { url: url }.merge(params))
    end

    def video_info(url, include_captions: true, **params)
      post("/v1/video/info", { url: url, include_captions: include_captions }.merge(params))
    end

    def video_download(url, format: "mp4", quality: "720", poll: true, max_polls: 40, **params)
      payload = { url: url, format: format, quality: quality }.merge(params)
      data = post("/v1/video/download", payload)
      return data unless poll

      polls = 0
      while data.is_a?(Hash) && data["status"] == "processing" && data["job_id"] && polls < max_polls
        sleep([data["retry_after_seconds"].to_f, 1.0].max)
        data = post("/v1/video/download", { job_id: data["job_id"] })
        polls += 1
      end
      data
    end

    def video_watch(url, **params)
      post("/v1/video/watch", { url: url }.merge(params))
    end

    def transcribe(audio_url, **params)
      post("/v1/audio/transcribe", { audio_url: audio_url }.merge(params))
    end

    def text_to_speech(text, voice: "aura-asteria-en", **params)
      post("/v1/speech/synthesize", { text: text, voice_model: voice }.merge(params))
    end

    def generate_image(prompt, **params)
      post("/v1/images/generate", { prompt: prompt }.merge(params))
    end

    def enrich_company(domain, **params)
      post("/v1/companies/find", { domain: domain }.merge(params))
    end

    def verify_email(email, **params)
      post("/v1/emails/verify", { email: email }.merge(params))
    end

    def find_email(first_name:, last_name:, domain:, **params)
      post("/v1/emails/find", { first_name: first_name, last_name: last_name, domain: domain }.merge(params))
    end

    def ask(request_text)
      post("/v1/agent", { request: request_text })
    end

    def run(capability, **params)
      post("/v1/agent", { capability: capability.to_s, params: params })
    end

    # Zero-credit operational endpoints
    def validate(capability, **params)
      post("/v1/agent/validate", { capability: capability.to_s, params: params })
    end

    def account
      get("/v1/account")
    end

    def usage(days: 7)
      get("/v1/usage?days=#{days.to_i}")
    end

    def topup(pack_id = "starter_500")
      get("/v1/account/topup?pack_id=#{URI.encode_www_form_component(pack_id.to_s)}&source=rubygems")
    end

    def get(path)
      request(:get, path)
    end

    def post(path, body = {})
      request(:post, path, body)
    end

    private

    def request(method, path, body = nil)
      raise AuthenticationError.new("Set SUPRSONIC_API_KEY or pass api_key: to Suprsonic::Client.new", status: 401) if @api_key.empty?

      uri = URI.parse("#{@base_url}#{path}")
      http = Net::HTTP.new(uri.host, uri.port)
      http.use_ssl = uri.scheme == "https"
      http.read_timeout = @timeout
      http.open_timeout = [15, @timeout].min

      req = method == :post ? Net::HTTP::Post.new(uri.request_uri) : Net::HTTP::Get.new(uri.request_uri)
      req["Authorization"] = "Bearer #{@api_key}"
      req["Content-Type"] = "application/json"
      req["Accept"] = "application/json"
      req["User-Agent"] = "suprsonic-ruby/#{Suprsonic::VERSION}"
      req.body = JSON.generate(body) if method == :post

      resp = http.request(req)
      parsed = parse_json(resp.body)
      code = resp.code.to_i

      if code >= 400 || (parsed.is_a?(Hash) && parsed["success"] == false)
        raise_error(code, parsed)
      end

      parsed.is_a?(Hash) && parsed.key?("data") ? parsed["data"] : parsed
    end

    def parse_json(text)
      return {} if text.nil? || text.empty?

      JSON.parse(text)
    rescue JSON::ParserError
      { "detail" => text.to_s[0, 300] }
    end

    def raise_error(status, payload)
      err = payload.is_a?(Hash) && payload["error"].is_a?(Hash) ? payload["error"] : (payload.is_a?(Hash) ? payload : {})
      msg = err["detail"] || err["title"] || payload["detail"] || "Suprsonic API error (HTTP #{status})"
      payment_url = err["payment_url"]
      offers = err["offers"]
      error_code = err["code"] || err["error_category"]
      msg = "#{msg} (Top up: #{payment_url})" if payment_url && !msg.include?(payment_url)

      klass = case status
              when 401, 403 then AuthenticationError
              when 402 then BillingError
              when 429 then RateLimitError
              else ApiError
              end
      raise klass.new(msg, status: status, code: error_code, payment_url: payment_url, offers: offers, raw: payload)
    end
  end
end
