# frozen_string_literal: true

module Suprsonic
  class Error < StandardError
    attr_reader :status, :code, :payment_url, :offers, :raw

    def initialize(message, status: nil, code: nil, payment_url: nil, offers: nil, raw: nil)
      super(message)
      @status = status
      @code = code
      @payment_url = payment_url
      @offers = offers
      @raw = raw
    end
  end

  class AuthenticationError < Error; end
  class BillingError < Error; end
  class RateLimitError < Error; end
  class ApiError < Error; end
end
