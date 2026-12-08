-- Para o banco dedicado confirmacao_teste; não executar nos bancos existentes.
-- Executar uma vez: a role suzano_envio_teste deve ser nova. Não inclui senha.
-- O identificador único não inclui destinatários, códigos ou credenciais.
BEGIN;

CREATE SCHEMA IF NOT EXISTS suzano_confirmacao_teste;

CREATE TABLE IF NOT EXISTS suzano_confirmacao_teste.envios (
    identificador UUID PRIMARY KEY,
    recebido_em TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE ROLE suzano_envio_teste LOGIN;
GRANT CONNECT ON DATABASE confirmacao_teste TO suzano_envio_teste;
GRANT USAGE ON SCHEMA suzano_confirmacao_teste TO suzano_envio_teste;
GRANT INSERT (identificador), SELECT (identificador)
    ON suzano_confirmacao_teste.envios TO suzano_envio_teste;

COMMIT;
