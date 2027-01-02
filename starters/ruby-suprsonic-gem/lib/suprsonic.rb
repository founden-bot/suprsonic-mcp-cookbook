# frozen_string_literal: true

require_relative "suprsonic/version"
require_relative "suprsonic/errors"
require_relative "suprsonic/client"

module Suprsonic
  def self.new(**kwargs)
    Client.new(**kwargs)
  end
end
