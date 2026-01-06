class Todoo < Formula
  include Language::Python::Virtualenv

  desc "Modern web UI to run and monitor Odoo tests via Docker"
  homepage "https://github.com/TON_USERNAME/todoo"
  url "https://github.com/TON_USERNAME/todoo/archive/refs/tags/v2.0.0.tar.gz"
  sha256 "REMPLACER_PAR_SHA256_DU_TARBALL"
  license "MIT"

  depends_on "node" => :build
  depends_on "python@3.12"

  def install
    # Build frontend
    cd "frontend" do
      system "npm", "install"
      system "npm", "run", "build"
      cp_r "out/.", "#{buildpath}/odoo_test_runner/static-v2/"
    end

    # Install Python package
    virtualenv_install_with_resources
  end

  test do
    assert_match "todoo", shell_output("#{bin}/todoo --help")
  end
end
