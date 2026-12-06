PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS calendario (
  id INTEGER PRIMARY KEY,
  tema TEXT NOT NULL,
  formato TEXT NOT NULL CHECK (formato IN ('reels-1080x1920', 'feed-1080x1350')),
  status TEXT NOT NULL DEFAULT 'planejado',
  publicar_em TEXT,
  criado_em TEXT NOT NULL DEFAULT (datetime('now')),
  atualizado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS media (
  id INTEGER PRIMARY KEY,
  caminho TEXT NOT NULL UNIQUE,
  tipo TEXT NOT NULL,
  mime_type TEXT,
  largura INTEGER,
  altura INTEGER,
  duracao_seg REAL,
  credito TEXT,
  metadados_json TEXT,
  criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS pacotes (
  id INTEGER PRIMARY KEY,
  calendario_id INTEGER REFERENCES calendario(id),
  formato TEXT NOT NULL,
  caminho TEXT NOT NULL,
  legenda TEXT,
  status TEXT NOT NULL DEFAULT 'rascunho',
  aprovado_em TEXT,
  criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS publicacoes (
  id INTEGER PRIMARY KEY,
  pacote_id INTEGER NOT NULL REFERENCES pacotes(id),
  plataforma TEXT NOT NULL DEFAULT 'instagram',
  status TEXT NOT NULL DEFAULT 'simulacao',
  instagram_media_id TEXT,
  publicado_em TEXT,
  erro TEXT,
  criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_calendario_status ON calendario(status);
CREATE INDEX IF NOT EXISTS idx_pacotes_status ON pacotes(status);
CREATE INDEX IF NOT EXISTS idx_publicacoes_status ON publicacoes(status);
