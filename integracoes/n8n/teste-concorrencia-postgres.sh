#!/usr/bin/env bash
# Para executar SOMENTE dentro do contêiner do banco dedicado de teste.
# Cria um identificador fictício e o preserva para fins de auditoria.
set -euo pipefail

if [[ "${POSTGRES_DB:-}" != 'confirmacao_teste' || "${POSTGRES_USER:-}" != 'suzano_teste' ]]; then
    printf '%s\n' 'Banco ou usuário diferente do esperado; teste cancelado.'
    exit 1
fi

teste_id="$(cat /proc/sys/kernel/random/uuid)"
testar() {
    psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v teste_id="$teste_id" <<'SQL'
BEGIN;
SET LOCAL ROLE suzano_envio_teste;
INSERT INTO suzano_confirmacao_teste.envios (identificador)
VALUES (:'teste_id'::uuid)
ON CONFLICT DO NOTHING RETURNING identificador;
SELECT pg_sleep(2);
COMMIT;
SQL
}
testar & primeiro=$!
testar & segundo=$!
wait "$primeiro"
wait "$segundo"
psql -X -qAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v teste_id="$teste_id" <<'SQL'
SELECT 'Reservas registradas: ' || COUNT(*)
FROM suzano_confirmacao_teste.envios WHERE identificador = :'teste_id'::uuid;
SQL
