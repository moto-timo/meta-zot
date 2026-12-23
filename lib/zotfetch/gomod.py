#
# SPDX-License-Identifier: GPL-2.0-only
#
# Adapted from BitBake.
#
"""
The gomod:// fetcher for BitBake 2.8

BitBake has this fetcher from 5.2 (walnascar) on. This is the GoMod class of
bb/fetch2/gomod.py from BitBake 2.18, without gomodgit://. The sha256sum
parameter is mandatory here.
"""

import os
import re
import shutil
import zipfile

import bb
from bb.fetch2 import MissingParameterError
from bb.fetch2.wget import Wget


def escape(path):
    """Escape capital letters using exclamation points."""
    return re.sub(r'([A-Z])', lambda m: '!' + m.group(1).lower(), path)


class GoMod(Wget):
    """Class to fetch Go modules from a Go module proxy via wget"""

    def supports(self, ud, d):
        return ud.type == 'gomod'

    def urldata_init(self, ud, d):
        proxy = d.getVar('GO_MOD_PROXY') or 'proxy.golang.org'
        moddir = d.getVar('GO_MOD_CACHE_DIR') or 'pkg/mod'

        for parm in ('version', 'sha256sum'):
            if parm not in ud.parm:
                raise MissingParameterError(parm, ud.url)

        module = ud.host
        if ud.path != '/':
            module += ud.path
        ud.parm['module'] = module
        version = ud.parm['version']

        ext = '.mod' if ud.parm.get('mod', '0') == '1' else '.zip'
        path = escape(f"{module}/@v/{version}{ext}")
        ud.url = bb.fetch2.encodeurl(
            ('https', proxy, '/' + path, None, None, None))
        ud.parm['downloadfilename'] = f"{module.replace('/', '.')}@{version}{ext}"
        ud.parm['name'] = f"{module}@{version}"
        # BitBake 2.8 looks for the checksum of a named URL under this key.
        ud.parm[ud.parm['name'] + '.sha256sum'] = ud.parm['sha256sum']
        ud.parm['unpackpath'] = os.path.join(moddir, 'cache/download', path)

        super().urldata_init(ud, d)

    def unpack(self, ud, rootdir, d):
        """Put the zip and go.mod files in the module cache."""
        unpackpath = os.path.join(rootdir, ud.parm['unpackpath'])
        unpackdir = os.path.dirname(unpackpath)
        bb.utils.mkdirhier(unpackdir)
        ud.unpack_tracer.unpack("file-copy", unpackdir)
        bb.note(f"Unpacking {os.path.basename(unpackpath)} to {unpackdir}/")
        shutil.copyfile(ud.localpath, unpackpath)

        if unpackpath.endswith('.zip'):
            module = ud.parm['module']
            with zipfile.ZipFile(ud.localpath) as zf:
                with open(unpackpath[:-len('.zip')] + '.mod', mode='wb') as mf:
                    try:
                        f = module + '@' + ud.parm['version'] + '/go.mod'
                        shutil.copyfileobj(zf.open(f), mf)
                    except KeyError:
                        # The module has no go.mod file, so synthesize one.
                        mf.write(f'module {module}\n'.encode())


if not any(m.__class__.__name__ == 'GoMod' for m in bb.fetch2.methods):
    bb.fetch2.methods.append(GoMod())
