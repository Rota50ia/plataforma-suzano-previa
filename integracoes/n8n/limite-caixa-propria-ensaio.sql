-- INSTALAÇÃO FICTÍCIA: somente no banco e com as roles de teste específicas.
-- Exclusivo para um futuro ensaio controlado na caixa do proprietário; não usar com alunos ou no banco do n8n.
BEGIN;
DO $guard$
BEGIN
  IF current_database() <> 'suzano_plataforma_teste' OR current_user <> 'suzano_plataforma_teste' THEN
    RAISE EXCEPTION 'Banco ou proprietario incorreto';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM pg_roles r WHERE r.rolname = 'suzano_receptor_n8n_teste'
      AND r.rolcanlogin AND NOT r.rolsuper AND NOT r.rolcreatedb
      AND NOT r.rolcreaterole AND NOT r.rolreplication AND NOT r.rolbypassrls AND NOT r.rolinherit
      AND NOT EXISTS (SELECT 1 FROM pg_auth_members m WHERE m.member = r.oid)
  ) THEN
    RAISE EXCEPTION 'Role de receptor indisponivel ou privilegiada';
  END IF;
END;
$guard$;
-- PROTÓTIPO ISOLADO: não executar no banco do n8n nem com dados de alunos.
-- Uma única reserva por hora, provisória e exclusiva deste ensaio.
CREATE SCHEMA suzano_receptor_caixa_propria;

CREATE TABLE suzano_receptor_caixa_propria.controle (
    id smallint PRIMARY KEY CHECK (id = 1),
    versao bigint NOT NULL DEFAULT 0
);
INSERT INTO suzano_receptor_caixa_propria.controle (id) VALUES (1);

CREATE TABLE suzano_receptor_caixa_propria.reservas (
    identificador uuid PRIMARY KEY,
    criado_em timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- A função é VOLATILE para que as consultas após a espera pelo bloqueio usem
-- uma visão atualizada em READ COMMITTED. O bloqueio dura até o fim da transação.
CREATE FUNCTION suzano_receptor_caixa_propria.reservar(p_identificador uuid)
RETURNS text LANGUAGE plpgsql VOLATILE SECURITY DEFINER
SET search_path = pg_catalog AS $$
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Isolamento de transacao nao suportado no ensaio';
    END IF;
    IF p_identificador IS NULL THEN
        RETURN 'invalido';
    END IF;

    UPDATE suzano_receptor_caixa_propria.controle SET versao = versao + 1 WHERE id = 1;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Controle de reserva indisponivel';
    END IF;

    IF EXISTS (SELECT 1 FROM suzano_receptor_caixa_propria.reservas WHERE identificador = p_identificador) THEN
        RETURN 'duplicado';
    END IF;

    IF (SELECT count(*) FROM suzano_receptor_caixa_propria.reservas
        WHERE criado_em > clock_timestamp() - interval '1 hour') >= 1 THEN
        RETURN 'limite';
    END IF;

    INSERT INTO suzano_receptor_caixa_propria.reservas (identificador) VALUES (p_identificador);
    RETURN 'aceito';
END;
$$;

REVOKE ALL ON SCHEMA suzano_receptor_caixa_propria FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA suzano_receptor_caixa_propria FROM PUBLIC;
REVOKE ALL ON FUNCTION suzano_receptor_caixa_propria.reservar(uuid) FROM PUBLIC;
GRANT USAGE ON SCHEMA suzano_receptor_caixa_propria TO suzano_receptor_n8n_teste;
GRANT EXECUTE ON FUNCTION suzano_receptor_caixa_propria.reservar(uuid) TO suzano_receptor_n8n_teste;
DO $verificacao$
BEGIN
  IF NOT has_database_privilege('suzano_receptor_n8n_teste', 'suzano_plataforma_teste', 'CONNECT')
     OR NOT has_schema_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria', 'USAGE')
     OR has_schema_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria', 'CREATE')
     OR NOT has_function_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria.reservar(uuid)', 'EXECUTE')
     OR has_table_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria.controle',
                            'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER')
     OR has_table_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria.reservas',
                            'SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER')
     OR has_any_column_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria.controle', 'SELECT, INSERT, UPDATE, REFERENCES')
     OR has_any_column_privilege('suzano_receptor_n8n_teste', 'suzano_receptor_caixa_propria.reservas', 'SELECT, INSERT, UPDATE, REFERENCES') THEN
    RAISE EXCEPTION 'Permissoes do receptor diferentes das previstas';
  END IF;
END;
$verificacao$;
COMMIT;
