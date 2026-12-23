#
# SPDX-License-Identifier: MIT
#

import textwrap

from oeqa.core.decorator.depends import OETestDepends
from oeqa.runtime.case import OERuntimeTestCase
from oeqa.runtime.decorator.package import OEHasPackage


class ZotTest(OERuntimeTestCase):
    URL = "http://127.0.0.1:8080"

    def check(self, cmd):
        status, output = self.target.run(cmd)
        self.assertEqual(status, 0, msg=f"{cmd}\n{output}")
        return output

    @OETestDepends(["ssh.SSHTest.test_ssh"])
    @OEHasPackage(["zot"])
    def test_service(self):
        self.check(f"curl -sSf --retry 20 --retry-delay 1 --retry-connrefused {self.URL}/v2/")
        self.assertEqual(self.check("systemctl is-active zot").strip(), "active")
        self.assertEqual(self.check("stat -c %U /proc/$(pidof zot)").strip(), "zot")

    @OETestDepends(["zot.ZotTest.test_service"])
    @OEHasPackage(["curl"])
    def test_push_pull(self):
        script = textwrap.dedent("""\
            set -e
            url=%s/v2/oeqa/test
            cd $(mktemp -d)
            printf '{}' > config
            dd if=/dev/urandom of=layer bs=1000 count=100 2>/dev/null
            digest() { echo "sha256:$(sha256sum $1 | cut -d' ' -f1)"; }
            push() {
                loc=$(curl -sSf -X POST -D - -o /dev/null $url/blobs/uploads/ | tr -d '\\r' | sed -n 's/^[Ll]ocation: //p')
                case $loc in /*) loc=%s$loc;; esac
                case $loc in *\\?*) sep='&';; *) sep='?';; esac
                curl -sSf -X PUT -H 'Content-Type: application/octet-stream' --data-binary @$1 "$loc${sep}digest=$(digest $1)"
            }
            push config
            push layer
            media=application/vnd.oci.image
            printf '{"schemaVersion":2,"mediaType":"%%s","config":{"mediaType":"%%s","digest":"%%s","size":2},"layers":[{"mediaType":"%%s","digest":"%%s","size":100000}]}' \\
                $media.manifest.v1+json $media.config.v1+json $(digest config) $media.layer.v1.tar $(digest layer) > manifest
            curl -sSf -X PUT -H "Content-Type: $media.manifest.v1+json" --data-binary @manifest $url/manifests/latest
            curl -sSf -H "Accept: $media.manifest.v1+json" -o manifest.pulled $url/manifests/latest
            curl -sSf -o layer.pulled $url/blobs/$(digest layer)
            cmp manifest manifest.pulled
            cmp layer layer.pulled
            """) % (self.URL, self.URL)
        self.check(f"cat > /tmp/zot-test.sh <<'EOF'\n{script}EOF\nsh /tmp/zot-test.sh")

    @OETestDepends(["zot.ZotTest.test_service"])
    def test_ui(self):
        self.assertIn("<title>", self.check(f"curl -sSfL {self.URL}/home"))

    @OETestDepends(["zot.ZotTest.test_push_pull"])
    @OEHasPackage(["zli"])
    def test_zli(self):
        self.assertIn("oeqa/test", self.check(f"zli repo list --url {self.URL}"))
