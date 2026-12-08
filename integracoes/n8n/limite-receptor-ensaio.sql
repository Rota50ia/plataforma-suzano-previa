-- PROTÓTIPO DE ENSAIO: não executar no banco do n8n ou com dados reais.
-- __ESQUEMA__ é substituído apenas pelo teste automatizado por um nome aleatório
-- validado. O número 3 é provisório e não representa política de produção.
CREATE SCHEMA __ESQUEMA__;

CREATE TABLE __ESQUEMA__.controle (
    id smallint PRIMARY KEY CHECK (id = 1),
    versao bigint NOT NULL DEFAULT 0
);
INSERT INTO __ESQUEMA__.controle (id) VALUES (1);

CREATE TABLE __ESQUEMA__.reservas (
    identificador uuid PRIMARY KEY,
    criado_em timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- A função é VOLATILE para que as consultas após a espera pelo bloqueio usem
-- uma visão atualizada em READ COMMITTED. O bloqueio dura até o fim da transação.
CREATE FUNCTION __ESQUEMA__.reservar(p_identificador uuid)
RETURNS text LANGUAGE plpgsql VOLATILE SECURITY INVOKER
SET search_path = pg_catalog AS $$
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Isolamento de transacao nao suportado no ensaio';
    END IF;
    IF p_identificador IS NULL THEN
        RETURN 'invalido';
    END IF;

    UPDATE __ESQUEMA__.controle SET versao = versao + 1 WHERE id = 1;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Controle de reserva indisponivel';
    END IF;

    IF EXISTS (SELECT 1 FROM __ESQUEMA__.reservas WHERE identificador = p_identificador) THEN
        RETURN 'duplicado';
    END IF;

    IF (SELECT count(*) FROM __ESQUEMA__.reservas
        WHERE criado_em > clock_timestamp() - interval '1 hour') >= 3 THEN
        RETURN 'limite';
    END IF;

    INSERT INTO __ESQUEMA__.reservas (identificador) VALUES (p_identificador);
    RETURN 'aceito';
END;
$$;
