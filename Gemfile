source "https://rubygems.org"

# Same Jekyll version and plugins that GitHub Pages uses to build the site
gem "github-pages", group: :jekyll_plugins

# Needed to run `jekyll serve` locally
gem "webrick"

# Windows support
platforms :windows, :mingw, :x64_mingw do
  # Use the openssl that ships with Ruby; newer versions fail to compile on Windows
  gem "openssl", "3.2.4"
  gem "tzinfo-data"
  gem "wdm", ">= 0.1.0"
end
