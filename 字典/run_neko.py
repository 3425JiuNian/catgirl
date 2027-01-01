#!/usr/bin/env python3
import maon
from _neko_engine import install as install_engine
from _neko_mutations import install as install_mutations
from _neko_profile import install as install_profile

if __name__ == '__main__':
    engine = install_engine(maon)
    install_mutations(maon, engine)
    install_profile(maon)
    maon.interactive()