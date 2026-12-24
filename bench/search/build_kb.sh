set -e
cd /opt/b/kbdep
[ -f eigen.tgz ] || curl -sfL -o eigen.tgz https://gitlab.com/libeigen/eigen/-/archive/bc3b39870ecb690a623a3f49149a358b95c5781d/eigen.tar.gz
sha256sum eigen.tgz pybind11-3.1.0.tar.gz
rm -rf /opt/b/kbsrc; cp -r /home/user/dirac-institute/kbmod /opt/b/kbsrc
tar xzf eigen.tgz -C /opt/b/kbsrc/include/eigen --strip-components 1
tar xzf pybind11-3.1.0.tar.gz -C /opt/b/kbsrc/lib/pybind11 --strip-components 1
export PATH=/root/.local/bin:$PATH VIRTUAL_ENV=/opt/b/kb
uv pip install -q --index-url https://download.pytorch.org/whl/cpu 'torch<=2.7.1' torchvision || uv pip install 'torch<=2.7.1' torchvision
uv pip install -q pytest
cd /opt/b/kbsrc && CMAKE_BUILD_PARALLEL_LEVEL=3 uv pip install .
/opt/b/kb/bin/python -c "import kbmod.search as k; print('gpu',k.kb_has_gpu())"
echo BUILD OK
