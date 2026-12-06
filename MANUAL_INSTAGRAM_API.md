# Manual: configurar a API oficial do Instagram (Meta) pra publicar automaticamente

Este manual é pra levar pro ChatGPT (ou pra seguir sozinho) e configurar, passo a passo,
o acesso oficial da Meta pra postar no Instagram via API — sem usar bot não-oficial
(que corre risco de banimento da conta).

## Pré-requisitos

1. A conta do Instagram precisa ser **Business** ou **Creator** (não pode ser pessoal).
   - No app do Instagram: Configurações → Conta → Mudar para conta profissional.
2. Essa conta do Instagram precisa estar **vinculada a uma Página do Facebook**.
   - Se não tiver página, crie uma em facebook.com/pages/create.
   - Vincule em: Configurações do Instagram → Conta vinculada → Facebook.
3. Você precisa ser administrador dessa Página do Facebook.

## Passo 1 — Criar o app no Meta for Developers

1. Acesse https://developers.facebook.com/apps e clique em **Criar app**.
2. Tipo de app: **Business** (Empresa).
3. Dê um nome ao app (ex.: o nome do projeto/canal) e associe à sua conta.
4. No painel do app, em **Adicionar produto**, adicione:
   - **Instagram Graph API** (ou "Instagram" dependendo da versão do painel)
   - **Login do Facebook pra Empresas** (Facebook Login for Business)

## Passo 2 — Conectar a Página e a conta do Instagram ao app

1. No app, vá em **Instagram → Configuração da API** (ou "Instagram Business Login").
2. Conecte a Página do Facebook que já está vinculada à conta do Instagram.
3. O painel deve mostrar o **Instagram Business Account ID** (anote esse ID, não é
   segredo, mas é necessário pra todas as chamadas).

## Passo 3 — Permissões necessárias

Para publicar automaticamente, o app precisa destas permissões:

- `instagram_basic`
- `instagram_content_publish`
- `pages_show_list`
- `pages_read_engagement`

Em modo de desenvolvimento, essas permissões já funcionam pra **administradores,
desenvolvedores e testers do app** (ou seja: pra você mesmo testar, não precisa
de revisão ainda).

## Passo 4 — Gerar o token de acesso

1. Use o **Graph API Explorer** (https://developers.facebook.com/tools/explorer/):
   - Selecione o app criado.
   - Selecione as permissões do Passo 3.
   - Gere o **User Access Token** (token de curta duração).
2. Troque o token de curta duração por um de **longa duração** (60 dias) com esta
   chamada (substitua os valores entre `< >`):

   ```
   GET https://graph.facebook.com/v19.0/oauth/access_token
     ?grant_type=fb_exchange_token
     &client_id=<APP_ID>
     &client_secret=<APP_SECRET>
     &fb_exchange_token=<TOKEN_CURTO>
   ```

3. Guarde o token de longa duração em local seguro (nunca no chat, nunca em
   repositório git) — ele precisa ser renovado antes de expirar (60 dias).

## Passo 5 — Testar a publicação (fluxo de 2 chamadas)

A API do Instagram publica em **2 etapas**: criar o "container" de mídia, depois
publicar esse container.

**5.1 — Criar o container (exemplo pra imagem):**

```
POST https://graph.facebook.com/v19.0/<IG_USER_ID>/media
  ?image_url=<URL_PUBLICA_DA_IMAGEM>
  &caption=<LEGENDA>
  &access_token=<TOKEN>
```

Isso devolve um `id` de criação (`creation_id`).

**5.2 — Publicar o container:**

```
POST https://graph.facebook.com/v19.0/<IG_USER_ID>/media_publish
  ?creation_id=<CREATION_ID>
  &access_token=<TOKEN>
```

Pra **vídeo/Reels**, o container usa `media_type=REELS` e `video_url` em vez de
`image_url` — a Meta processa o vídeo antes de ficar pronto pra publicar (é preciso
checar o status do container antes do passo 5.2).

## Passo 6 — Revisão do app (App Review)

Enquanto o app estiver em modo "Desenvolvimento", só contas marcadas como admin/
desenvolvedor/tester no painel conseguem publicar. Pra publicar em qualquer conta
business sem precisar cadastrar cada uma como tester, é preciso passar pela
**revisão do app (App Review)**:

1. Em **App Review → Permissions and Features**, solicite `instagram_content_publish`
   pra uso em produção.
2. A Meta pede: descrição do caso de uso, screencast mostrando o fluxo funcionando,
   e política de privacidade pública do app.
3. Revisão pode levar de alguns dias a semanas.

**Se o uso é só pra você mesmo (sua própria conta), pode pular essa revisão** —
basta se cadastrar como admin/tester do próprio app.

## Limites e regras importantes

- Limite de **25 publicações por conta em 24h** via API.
- Imagem: JPEG, até 8MB. Vídeo/Reels: MP4 ou MOV, até 300s (Reels), proporções
  específicas (recomendado 9:16 pra Reels).
- Stories **não tem publicação automática** pela API básica (recurso limitado/
  não disponível pra a maioria dos apps).
- Toda mídia publicada via API precisa estar hospedada numa **URL pública**
  acessível pela Meta (não dá pra subir arquivo local direto).

## Resumo pro ChatGPT

Se for pedir ajuda ao ChatGPT com isso, o contexto resumido é: "Tenho uma conta
Instagram Business vinculada a uma Página do Facebook. Quero publicar fotos/Reels
automaticamente via Graph API da Meta. Já tenho o app criado em
developers.facebook.com, só preciso de ajuda pra [passo específico: gerar token /
montar a chamada de publicação / entender erro X]."
