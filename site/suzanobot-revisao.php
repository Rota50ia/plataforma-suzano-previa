<?php
/* Ponte da prévia protegida. A configuração fica fora das pastas públicas. */
declare(strict_types=1);

if (function_exists('ini_set')) @ini_set('display_errors', '0');
if (function_exists('set_time_limit')) @set_time_limit(210);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function resposta(int $status, array $dados): void {
    http_response_code($status);
    echo json_encode($dados, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    resposta(405, ['erro' => 'Método indisponível.']);
}
/* REMOTE_USER deve vir da autenticação do servidor, não do corpo ou cabeçalho enviado pelo cliente. */
if (empty($_SERVER['REMOTE_USER']) || ($_SERVER['AUTH_TYPE'] ?? '') !== 'Basic') {
    resposta(403, ['erro' => 'Acesso privado indisponível.']);
}
if (($_SERVER['HTTP_ORIGIN'] ?? '') !== 'https://suzano2.suzanoexpress.com.br') {
    resposta(403, ['erro' => 'Origem não autorizada.']);
}
if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') {
    resposta(415, ['erro' => 'Solicitação inválida.']);
}
$tamanho = filter_var($_SERVER['CONTENT_LENGTH'] ?? null, FILTER_VALIDATE_INT);
if ($tamanho === false || $tamanho === null || $tamanho < 1 || $tamanho > 12000) {
    resposta(413, ['erro' => 'Tamanho de solicitação inválido.']);
}
$entrada = file_get_contents('php://input', false, null, 0, 12001);
$objeto = is_string($entrada) ? json_decode($entrada, true) : null;
if (!is_array($objeto) || array_keys($objeto) !== ['pergunta'] || !is_string($objeto['pergunta'])) {
    resposta(400, ['erro' => 'Pergunta inválida.']);
}
$pergunta = trim($objeto['pergunta']);
$caracteres = preg_match_all('/./us', $pergunta);
if ($pergunta === '' || $caracteres === false || $caracteres > 1000) {
    resposta(400, ['erro' => 'Informe uma pergunta de até 1.000 caracteres.']);
}

/* O diretório deve estar no HOME real da conta, fora das pastas publicadas. */
$conta = function_exists('posix_getpwuid') && function_exists('posix_geteuid') ? posix_getpwuid(posix_geteuid()) : false;
$home = is_array($conta) ? ($conta['dir'] ?? '') : '';
if ($home === '') $home = getenv('HOME') ?: '';
$home = $home !== '' ? realpath($home) : false;
$documento = realpath($_SERVER['DOCUMENT_ROOT'] ?? '');
$privado = $home ? realpath($home . '/.suzanobot') : false;
if (!$home || !$documento || !$privado || strpos($privado . '/', $home . '/') !== 0 ||
    strpos($privado . '/', $documento . '/') === 0) {
    resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
}
$caminhoConfig = $privado . '/revisao.json';
if (is_link($caminhoConfig) || !is_readable($caminhoConfig)) {
    resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
}
$config = json_decode((string) file_get_contents($caminhoConfig), true);
$url = is_array($config) ? ($config['url'] ?? '') : '';
$token = is_array($config) ? ($config['token'] ?? '') : '';
$partes = is_string($url) ? parse_url($url) : false;
if (!$partes || ($partes['scheme'] ?? '') !== 'https' ||
    !preg_match('/^[a-z0-9.-]+$/i', $partes['host'] ?? '') ||
    ($partes['path'] ?? '') !== '/v1/revisao/responder' ||
    isset($partes['user']) || isset($partes['pass']) || isset($partes['query']) || isset($partes['fragment']) ||
    !is_string($token) || !preg_match('/^[\x21-\x7e]{32,1024}$/D', $token)) {
    resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
}
if (!function_exists('curl_init')) resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);

/* Limite simples por instalação, armazenado fora do site e sem registrar perguntas. */
$limite = $privado . '/limite-revisao.json';
if (is_link($limite)) resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
if (function_exists('umask')) umask(0077);
$arquivo = fopen($limite, 'c+');
if (!$arquivo || !flock($arquivo, LOCK_EX)) resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
$agora = time();
$anterior = (string) stream_get_contents($arquivo);
$registros = $anterior === '' ? [] : json_decode($anterior, true);
if (!is_array($registros)) {
    flock($arquivo, LOCK_UN);
    fclose($arquivo);
    resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
}
$registros = array_values(array_filter($registros, static function ($valor) use ($agora) {
    return is_int($valor) && $valor > $agora - 3600 && $valor <= $agora;
}));
if (count($registros) >= 60) {
    flock($arquivo, LOCK_UN);
    fclose($arquivo);
    resposta(429, ['erro' => 'Limite temporário de perguntas atingido. Tente novamente mais tarde.']);
}
$registros[] = $agora;
rewind($arquivo);
$serializado = json_encode($registros);
$gravado = is_string($serializado) && ftruncate($arquivo, 0) &&
    fwrite($arquivo, $serializado) === strlen($serializado) && fflush($arquivo);
flock($arquivo, LOCK_UN);
fclose($arquivo);
if (!$gravado) resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);

$recebido = '';
$curl = curl_init($url);
if ($curl === false) resposta(503, ['erro' => 'Revisão temporariamente indisponível.']);
curl_setopt_array($curl, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => json_encode(['pergunta' => $pergunta], JSON_UNESCAPED_UNICODE),
    CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Authorization: Bearer ' . $token],
    CURLOPT_RETURNTRANSFER => false,
    CURLOPT_FOLLOWLOCATION => false,
    CURLOPT_SSL_VERIFYPEER => true,
    CURLOPT_SSL_VERIFYHOST => 2,
    CURLOPT_CONNECTTIMEOUT => 10,
    CURLOPT_TIMEOUT => 200,
    CURLOPT_PROXY => '',
    CURLOPT_WRITEFUNCTION => static function ($ch, string $parte) use (&$recebido): int {
        if (strlen($recebido) + strlen($parte) > 200000) return 0;
        $recebido .= $parte;
        return strlen($parte);
    },
]);
$executou = curl_exec($curl);
$status = (int) curl_getinfo($curl, CURLINFO_HTTP_CODE);
curl_close($curl);
$dados = $executou ? json_decode($recebido, true) : null;
if ($status !== 200 || !is_array($dados) || !isset($dados['resposta']) || !is_string($dados['resposta'])) {
    resposta(503, ['erro' => 'Não foi possível consultar o SuzanoBot agora.']);
}
$fontes = [];
foreach (($dados['fontes'] ?? []) as $fonte) {
    if (is_array($fonte) && is_string($fonte['referencia'] ?? null) && is_string($fonte['titulo'] ?? null)) {
        $fontes[] = ['referencia' => $fonte['referencia'], 'titulo' => $fonte['titulo']];
    }
}
resposta(200, ['resposta' => $dados['resposta'], 'fontes' => $fontes]);
