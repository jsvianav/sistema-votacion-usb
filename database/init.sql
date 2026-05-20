-- ============================================================
-- Sistema de Votación - Facultad de Ingeniería USB Cali 2025
-- ============================================================

-- Tabla de candidatos (mascotas)
CREATE TABLE IF NOT EXISTS candidatos (
    id          SERIAL PRIMARY KEY,
    nombre      VARCHAR(100)  NOT NULL,
    emoji       VARCHAR(10)   NOT NULL,
    descripcion VARCHAR(255)
);

-- Tabla de votos
-- La restricción UNIQUE en 'codigo' es la garantía principal
-- de que cada estudiante solo puede votar una vez, incluso
-- ante condiciones de carrera a nivel de aplicación.
CREATE TABLE IF NOT EXISTS votos (
    id           SERIAL PRIMARY KEY,
    codigo       VARCHAR(50)   UNIQUE NOT NULL,
    candidato_id INTEGER       NOT NULL REFERENCES candidatos(id),
    timestamp    TIMESTAMPTZ   DEFAULT NOW()
);

-- Índice para acelerar las consultas de resultados
CREATE INDEX IF NOT EXISTS idx_votos_candidato ON votos(candidato_id);

-- Candidatos iniciales
INSERT INTO candidatos (nombre, emoji, descripcion) VALUES
    ('Jaguar',          '🐆', 'Felino poderoso, símbolo de fuerza y agilidad'),
    ('Águila Real',     '🦅', 'Ave majestuosa, símbolo de libertad y visión'),
    ('Oso de Anteojos', '🐻', 'Oso nativo colombiano, símbolo de resistencia'),
    ('Cóndor Andino',   '🦢', 'Ave emblema de los Andes, símbolo de soberanía'),
    ('Zorro Andino',    '🦊', 'Astuto y adaptable, símbolo de ingenio');
