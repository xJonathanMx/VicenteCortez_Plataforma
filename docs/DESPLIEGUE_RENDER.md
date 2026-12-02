# Despliegue en Render con dominio propio

Guía para publicar la plataforma en [Render](https://render.com) con plan pagado, dominio propio
y envío de correos. La configuración está en [`render.yaml`](../render.yaml) (Blueprint).

## Qué se crea

| Servicio      | Tipo                    | Qué hace                                               |
| ------------- | ----------------------- | ------------------------------------------------------ |
| `fdvc-web`    | Web Service, **Starter** | La plataforma. Siempre encendida, HTTPS automático.   |
| `fdvc-envios` | Cron Job, cada 15 min   | `procesar_envios`: valoraciones y recordatorios.        |

Los dos usan el mismo `Dockerfile` y la misma `SECRET_KEY`, generada por Render en el grupo `fdvc-comun`.

> **Por qué hace falta el plan pagado:** desde septiembre de 2025 Render bloquea la salida a los
> puertos SMTP 25, 465 y 587 en los servicios **Free**. Sin plan pagado, los correos de valoración
> y de recuperar contraseña no salen. En los planes pagados funcionan los puertos 465 y 587; el 25
> sigue bloqueado, pero no se usa.

## Costo aproximado (mensual)

Precios de referencia a diciembre de 2026. Confírmenlos en [render.com/pricing](https://render.com/pricing).

| Ítem                                    | Costo                                    |
| --------------------------------------- | ---------------------------------------- |
| Web Service Starter (512 MB, 0,5 CPU)   | USD 7                                    |
| Cron Job (cobro por minuto, con mínimo) | ~USD 1                                   |
| Base de datos Supabase (plan Free)      | USD 0                                    |
| Dominio `.cl` en NIC Chile              | ~CLP 9.940 + IVA **al año**              |
| Correo (Gmail o Brevo, ver abajo)       | USD 0                                    |
| **Total**                               | **~USD 8 al mes + dominio anual**        |

Opcional: Render Postgres en la misma región (~USD 6 al mes o más) en vez de Supabase. Las páginas
cargan más rápido, porque cada consulta viaja 1 ms en vez de ~120 ms hasta São Paulo.

## 1. Base de datos (Supabase)

1. En Supabase: _Connect → Connection string → **Session pooler**_. Copia la URI, que tiene esta forma:
   `postgresql://postgres.xxxxx:CLAVE@aws-0-sa-east-1.pooler.supabase.com:5432/postgres`
2. Usa el **pooler**, no la conexión directa (`db.xxxxx.supabase.co`): la directa es solo IPv6 y Render no la alcanza.

## 2. Crear los servicios en Render

1. Inicia sesión en Render con la cuenta que tiene la membresía y conecta GitHub.
2. _New → **Blueprint**_ → elige el repositorio `VicenteCortez_Plataforma`, rama `main`.
3. Render lee `render.yaml` y pide los valores marcados como secretos:

   | Variable               | Valor                                                          |
   | ---------------------- | -------------------------------------------------------------- |
   | `DATABASE_URL`         | La URI del paso 1 (en los dos servicios)                       |
   | `ALLOWED_HOSTS`        | `fichas.vicentecortez.cl` (tu dominio, sin `https://`)         |
   | `CSRF_TRUSTED_ORIGINS` | `https://fichas.vicentecortez.cl`                              |
   | `SITIO_URL`            | `https://fichas.vicentecortez.cl` (en los dos servicios)       |

   Si todavía no tienen dominio, dejen `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` vacíos y pongan
   `https://fdvc-web.onrender.com` en `SITIO_URL`. La dirección `.onrender.com` se acepta sola.
4. _Apply_. La primera construcción tarda unos minutos. Al arrancar se aplican las migraciones.
5. Datos base y contraseña del administrador: en `fdvc-web` → _Shell_:

   ```bash
   python manage.py cargar_datos_iniciales        # SIN --demo en producción
   python manage.py changepassword <RUN sin DV>   # Vicente y Violeta
   ```

> **Importante:** la `SECRET_KEY` cifra la contraseña del correo. No la cambien después de
> configurar el correo. Si cambia, hay que volver a escribir la contraseña en la plataforma.

> **Supabase de antes:** si apuntan `DATABASE_URL` a la base que ya usaban en local, la contraseña
> de correo guardada allí se cifró con la `SECRET_KEY` local. Vuelvan a escribirla en
> _Valoraciones → Canales y mensajes → Cuenta de correo_.

## 3. Dominio propio

1. Compren el dominio, por ejemplo `vicentecortez.cl` en [nic.cl](https://www.nic.cl).
   NIC Chile no administra los registros DNS: hay que indicarle servidores DNS. La opción gratuita
   más simple es [Cloudflare](https://www.cloudflare.com) (plan Free): agreguen el dominio allí y
   copien en NIC Chile los dos _nameservers_ que entrega Cloudflare.
2. En Render: `fdvc-web` → _Settings → Custom Domains → Add_ → `fichas.vicentecortez.cl`.
3. En el DNS (Cloudflare) creen el registro que indica Render:

   | Tipo    | Nombre   | Valor                     | Proxy (Cloudflare)         |
   | ------- | -------- | ------------------------- | -------------------------- |
   | `CNAME` | `fichas` | `fdvc-web.onrender.com`   | **DNS only** (nube gris)   |

   Para usar el dominio raíz (`vicentecortez.cl`) en vez de un subdominio, Render indica un
   registro `A`. Copien el valor exacto que muestra la pantalla de Render.
4. En Render, pulsen _Verify_. El certificado HTTPS se emite y se renueva solo, sin costo.
5. Revisen que `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` y `SITIO_URL` tengan el dominio, y guarden.

## 4. Correo

La cuenta se configura en la plataforma: _Valoraciones → Canales y mensajes → Cuenta de correo_.
Envíen un **correo de prueba** desde esa pantalla después de guardar.

| Opción                                                       | Costo                                          | Remitente                        | Límite diario          |
| ------------------------------------------------------------ | ---------------------------------------------- | -------------------------------- | ---------------------- |
| **A. Gmail gratuito** (recomendada para partir)              | Gratis                                         | `peluqueria...@gmail.com`        | ~500 destinatarios     |
| **B. Brevo con dominio propio** (ya soportado)               | Gratis                                         | `no-responder@vicentecortez.cl`  | 300 correos            |
| C. Google Workspace                                          | USD 7 por usuario al mes (anual) o 8,40 (mensual) + IVA | `contacto@vicentecortez.cl` | 2.000                  |

**Gmail no cobra por enviar correos por SMTP.** Solo se paga Google Workspace si quieren buzones
completos con el dominio (`@vicentecortez.cl`) para leer y responder desde Gmail.

- **A. Gmail gratuito:** creen una cuenta `@gmail.com` para la peluquería, activen la verificación
  en 2 pasos y generen una contraseña de aplicación en `myaccount.google.com/apppasswords`.
  Servidor `smtp.gmail.com`, puerto 587, STARTTLS. Las cuentas institucionales (`@duocuc.cl`) no sirven.
- **B. Brevo:** creen una cuenta en brevo.com, verifiquen el dominio (Brevo da registros DNS SPF,
  DKIM y DMARC para Cloudflare) y usen _SMTP & API → SMTP_: servidor `smtp-relay.brevo.com`,
  puerto 587, el usuario `xxxx@smtp-brevo.com` y como correo remitente `no-responder@vicentecortez.cl`.
  Así los correos salen con el dominio y llegan menos a spam.
- **Recibir correos en el dominio gratis:** con _Cloudflare Email Routing_, `contacto@vicentecortez.cl`
  se reenvía al Gmail de la peluquería. Pongan esa dirección en «Responder a».

Con unos 30 peluqueros, el volumen esperado es de decenas de correos al día, dentro del límite de A o B.

## 5. Antes de abrirla a la peluquería

- `DEBUG=False` (ya viene así en `render.yaml`).
- **No** definan `INGRESO_RAPIDO`: los botones de ingreso rápido quedan apagados en producción.
- No carguen datos `--demo`. Si los cargaron para probar, eliminen esos usuarios o usen una base nueva.
- Prueben: iniciar sesión, recuperar contraseña (llega el correo), cerrar una ficha y revisar en
  _Logs_ de `fdvc-envios` que la valoración se envía al día siguiente.

## Actualizaciones

Cada `push` a `main` vuelve a desplegar `fdvc-web` y `fdvc-envios` automáticamente.
Las migraciones se aplican al arrancar el contenedor.
