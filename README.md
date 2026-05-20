# 🗳️ Sistema de Votación Distribuido
**Facultad de Ingeniería · Universidad de San Buenaventura Cali · 2025**

Proyecto universitario de Sistemas Operativos y Redes de Computadores.  
Aplicación web distribuida en contenedores Docker para elegir la mascota de la Facultad de Ingeniería.

---

## ¿Cómo funciona?

El sistema está compuesto por **tres servicios** que corren en contenedores Docker y se comunican a través de una red interna privada:

```
Navegador → [Nginx :80] → [Flask API :5000] → [PostgreSQL :5432]
```

| Servicio | Tecnología | Función |
|---|---|---|
| **Frontend** | HTML + CSS + JS / Nginx | Interfaz de votación servida al navegador |
| **Backend** | Python / Flask | API REST que procesa los votos |
| **Base de datos** | PostgreSQL 15 | Almacena candidatos y votos |

### Flujo de un voto
1. El estudiante ingresa su código y selecciona una mascota
2. El frontend envía la petición al backend a través del proxy de Nginx (`/api/votar`)
3. El backend verifica en PostgreSQL si el código ya votó
4. Si no ha votado → registra el voto y responde con éxito
5. Si ya votó → rechaza la petición con un mensaje de error
6. Los resultados se actualizan en tiempo real cada 5 segundos

### Garantía de voto único
La protección contra votos duplicados opera en **dos capas**:
- **Aplicación**: el backend consulta la BD antes de insertar
- **Base de datos**: restricción `UNIQUE` en la columna `votos.codigo`, que rechaza duplicados incluso ante peticiones simultáneas

---

## Requisitos

- [Docker](https://docs.docker.com/get-docker/) ≥ 24
- [Docker Compose](https://docs.docker.com/compose/) ≥ 2
- Puertos **80** y **5433** disponibles en la máquina

---

## Levantar el sistema

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd voting-system

# Construir imágenes e iniciar todos los servicios
docker-compose up --build
```

El sistema tarda ~30 segundos en inicializarse la primera vez.

### Detener

```bash
# Detener sin borrar datos
docker-compose down

# Detener y borrar la base de datos
docker-compose down -v
```

---

## URLs

| Recurso | URL |
|---|---|
| **Aplicación web** | http://localhost |
| API – Health check | http://localhost/api/health |
| API – Candidatos | http://localhost/api/candidatos |
| API – Resultados | http://localhost/api/resultados |

---

## Probar el sistema

### Desde el navegador
1. Abrir http://localhost
2. Ingresar un código de estudiante (ej: `A00123456`)
3. Seleccionar una mascota candidata
4. Presionar **Emitir Voto**
5. Intentar votar de nuevo con el mismo código → el sistema lo rechaza

### Desde la terminal
```bash
# Votar
curl -X POST http://localhost/api/votar \
  -H "Content-Type: application/json" \
  -d '{"codigo": "A00123456", "candidato_id": 1}'

# Ver resultados
curl http://localhost/api/resultados

# Ver votos en la base de datos
docker exec -it voting_db psql -U admin -d votacion -c "SELECT * FROM votos;"
```

---

## Arquitectura de red

```
┌──────────────── HOST ─────────────────────────────────┐
│                                                        │
│  Navegador ──:80──► voting_frontend (Nginx)            │
│                           │                            │
│                     proxy /api/ ──► voting_backend     │
│                                        (Flask :5000)   │
│                                            │            │
│                                     voting_db           │
│                                    (PostgreSQL :5432)   │
│                                                        │
│              Red Docker interna: voting_net            │
└────────────────────────────────────────────────────────┘
```

- **Red bridge** (`voting_net`): los contenedores se comunican por nombre, sin exponer puertos innecesarios al host
- **Proxy inverso**: Nginx reenvía `/api/*` al backend, evitando problemas de CORS
- **Healthchecks**: Docker espera a que cada servicio esté listo antes de arrancar el siguiente (`db → backend → frontend`)
- **Volumen persistente**: los datos de PostgreSQL sobreviven a reinicios del contenedor

---

## Candidatos

| # | Mascota | Descripción |
|---|---|---|
| 1 | 🐆 Jaguar | Felino poderoso, símbolo de fuerza y agilidad |
| 2 | 🦅 Águila Real | Ave majestuosa, símbolo de libertad y visión |
| 3 | 🐻 Oso de Anteojos | Oso nativo colombiano, símbolo de resistencia |
| 4 | 🦢 Cóndor Andino | Ave emblema de los Andes, símbolo de soberanía |
| 5 | 🦊 Zorro Andino | Astuto y adaptable, símbolo de ingenio |

---

*Sistemas Operativos y Redes de Computadores · USB Cali · 2025*
