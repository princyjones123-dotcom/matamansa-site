# Mata Mansa — site

Site da casa Mata Mansa (Itacaré/BA), cliente da Facilite. Página única `index.html` + `img/` + `video/`.

- Endereço: matamansa.com.br (GitHub Pages, arquivo CNAME). Tudo que chega ao GitHub vai ao ar na hora.
- Reservas, preços, datas ocupadas, contrato e pagamento vêm do sistema da Facilite (`ADMIN` = painel.facilitetemporada.com.br, `SLUG` = mata-mansa, repositório nature-house-site).
- Pagamento na conta do Mercado Pago do proprietário (segredo MP_TOKEN_MATA_MANSA na Cloudflare). Nunca escrever tokens no código.
- WhatsApp: toda conversa começa com a frase do idioma da página (filtro do robô): "Olá! Quero saber sobre a Mata Mansa" · "Hi! I'd like to know about Mata Mansa" · "¡Hola! Quiero saber sobre Mata Mansa" · "Bonjour ! Je voudrais en savoir plus sur Mata Mansa".
- Fotos e logo originais, sem edição nem IA. Design próprio (verde militar, madeira e areia), diferente do Nature House.

## Idiomas (desde 17/12/2026)
- Português em `/` (fonte única: `index.html`). Inglês em `/en/`, espanhol em `/es/`, francês em `/fr/` — endereços usados nos anúncios internacionais; não mudar.
- `en/`, `es/` e `fr/index.html` são GERADOS: nunca editar à mão. Depois de mudar o `index.html` ou as traduções em `_i18n/*.json`, rodar `python3 _build/build.py` (avisa se algum texto ficou sem tradução) e enviar tudo junto.
- Texto novo no site: no HTML basta escrever em português; no script, passar por `t("texto em português", {var})`. Depois incluir a tradução nos três `_i18n/*.json` (a chave é o texto em português).
- Imagens e vídeos com caminho absoluto (`/img/...`, `/video/...`), para servirem às páginas dos idiomas.
- O contrato e as mensagens de erro do painel continuam em português. CPF é obrigatório na reserva pelo site; quem não tem é orientado a reservar pelo WhatsApp.
- Não citar Airbnb, piscina nem churrasqueira em nenhum idioma.
