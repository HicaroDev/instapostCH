# Registros de aprovação humana

Esta pasta guarda **somente** aprovações humanas reais. Nenhum registro foi criado aqui de forma artificial.

Formato exigido pelo gate de publicação (`app/scripts/publicar-story.py::verificar_aprovacao` e `publicar-video-story.py`):

- Nome do arquivo: `<ID>.json`, com o mesmo ID do arquivo publicado (ex.: `S01.json` para `S01.png`; `V01.json` para `V01.mp4`).
- Campos obrigatórios:
  - `status`: deve ser exatamente `APROVADO`.
  - `aprovado_por`: nome ou papel de quem aprovou. Não pode estar vazio.
  - `sha256`: hash SHA-256 do arquivo aprovado. Se o arquivo mudar, a aprovação deixa de valer.

Sem um registro válido, o gate bloqueia a publicação e grava "BLOQUEADO" no log.
