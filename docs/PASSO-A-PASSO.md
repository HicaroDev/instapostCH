# InstaPost — Passo a passo

Este documento reúne três tarefas. Não coloque senhas nem tokens aqui.

## 1. Criar o API Token da Cloudflare (para gerar imagens)

1. Entre em dash.cloudflare.com com sua conta.
2. Clique no seu perfil > **My Profile** > **API Tokens** > **Create Token**.
3. Clique em **Começar do zero** (Custom). Não use templates com muitas permissões.
4. Nome do token: `instapost-imagens`.
5. Adicione só a permissão **Workers AI** (Read e Edit).
6. Crie o token e copie o valor (ele aparece uma vez só).
7. Abra o arquivo `C:\DEV\instaPost\.env` e preencha a linha `CLOUDFLARE_API_TOKEN=` com o valor copiado.
8. O `CLOUDFLARE_ACCOUNT_ID` já está preenchido.

Verificação: o arquivo `.env` deve ter as duas linhas preenchidas. Não envie o token para ninguém.

## 2. Postar automaticamente no Instagram, em várias contas

Pré-requisitos (por conta):
- Conta do Instagram do tipo **Profissional** (Criador ou Empresa).
- Página do Facebook vinculada à conta.
- Acesso concedido pelo dono da conta (a sua, ou a do cliente, que autoriza você).
- Um app criado no Meta for Developers, com a API do Instagram (Graph API).

Passos:
1. Crie um app em developers.facebook.com e adicione o produto **Instagram**.
2. Para cada conta, gere um token de acesso de longa duração (o dono da conta autoriza o app).
3. Guarde os tokens no `.env`, um por conta (exemplo: `IG_TOKEN_CONTA1=`, `IG_TOKEN_CLIENTE1=`), nunca no código.
4. Liste as contas em um arquivo de configuração, sem tokens (exemplo: nome, ID da conta, pasta de imagens).
5. Crie uma fila: cada post tem imagem, legenda, conta de destino, data e horário.
6. Um agendador roda de tempos em tempos, publica o que está na hora certa e marca como publicado.
7. Antes de publicar de verdade, teste com uma conta sua e um post de teste.

Pontos de atenção:
- A API oficial exige revisão da Meta para algumas permissões. Pode levar dias ou semanas.
- Não use ferramentas que pedem sua senha do Instagram.
- Cada cliente precisa autorizar o seu app.

## 3. Colocar uma imagem no site Gilardi3D com AR

1. Coloque o arquivo `.ifc` na pasta `.ifc/` do projeto Gilardi3D.
2. Gere o AR com: `node scripts/ifc-to-ar.mjs .ifc/<arquivo>.ifc .ifc/ar 50`.
3. Em `src/lib/features.ts`, adicione uma entrada em `PUBLIC_PROJECTS` com `slug`, `title`, `fileName`, `size` e `ar` (os caminhos dos USDZ).
4. Faça commit e push na `main`. A Vercel publica sozinha.
5. Confira em `https://gilardi3d.vercel.app/?projeto=<slug>`.

Observação: sem o campo `ar`, o projeto aparece no site, mas o botão "Ver em AR" fica oculto.
