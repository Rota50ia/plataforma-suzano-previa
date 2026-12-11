#!/usr/bin/env python3
"""Ensaio fictício em fluxo separado, sem Gmail, banco remoto ou limite."""
import testar_confirmacao_ensaio_v3 as ensaio

if __name__ == '__main__':
    ensaio.URL = ('https://edilson-dark-n8n.7lvlou.easypanel.host/'
                  'webhook-test/suzano-confirmacao-ensaio-isolado-sem-limite')
    raise SystemExit(ensaio.main())
