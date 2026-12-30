# NDS-Signer

![NDS-Signer: SeedSigner en una Nintendo DSi](../images/hero.jpg)

**Un firmador de transacciones Bitcoin (PSBT) sin conexión y sin memoria
para la Nintendo DSi, que ejecuta el propio código de
[SeedSigner](https://github.com/SeedSigner/seedsigner).**

*[Read in English](../../README.md)*

> ⚠️ **Versión alfa (v0.2.3-alpha).** Nadie la ha auditado. Pruébala en
> testnet/signet o con cantidades que puedas permitirte perder.

Una Nintendo DSi ya tiene lo que necesita un SeedSigner: cámara, dos
pantallas (una táctil), batería y ninguna red de la que fiarse. De segunda
mano cuesta menos que las piezas de un firmador casero, y en un cajón parece
un juguete viejo, no una cartera de bitcoin. Por qué existe este proyecto:
[por-que.md](por-que.md).

**[▶ Míralo funcionar](https://odysee.com/@ndssigner:9/nds-signer-demo:2)** (2 min).

**Nadie la fabricó pensando en Bitcoin.** No hay ningún aparato de Bitcoin
que alguien pueda manipular camino de tu casa: compras una consola de
segunda mano en cualquier parte, descargas la ROM (por Tor si quieres),
compruebas su SHA-256 o la compilas tú (la compilación es reproducible) y la
copias a una tarjeta SD. En 2026, dispositivos Ledger y Trezor vendidos por
un revendedor llevaban implantes ocultos que leían la semilla de la
pantalla; un implante pensado para usuarios de Bitcoin no tiene motivo para
estar en una consola de una tienda de segunda mano.

**Qué necesitas:** una Nintendo DSi o DSi XL (de segunda mano, unos 50 $),
una tarjeta SD y el lanzador homebrew Unlaunch. La
[guía de instalación](instalar.md) te lleva desde ahí hasta la primera firma
de prueba.

## Capturas

Pantalla de arriba y de abajo de la DSi, dibujadas con las fuentes de la ROM
por el simulador de los tests (textos en inglés; en la consola salen en tu
idioma):

<table>
<tr><td align="center"><img src="../images/home.png" width="190" alt="Inicio"><br><sub>Inicio</sub></td><td align="center"><img src="../images/review.png" width="190" alt="Revisar la transacción"><br><sub>Revisar la transacción</sub></td><td align="center"><img src="../images/recipient.png" width="190" alt="Dirección de cada destinatario"><br><sub>Dirección de cada destinatario</sub></td><td align="center"><img src="../images/math.png" width="190" alt="Las cuentas cuadran"><br><sub>Las cuentas cuadran</sub></td></tr>
<tr><td align="center"><img src="../images/signed-qr.png" width="190" alt="Transacción firmada, QR animado"><br><sub>Transacción firmada, QR animado</sub></td><td align="center"><img src="../images/addresses.png" width="190" alt="Direcciones con su QR"><br><sub>Direcciones con su QR</sub></td><td align="center"><img src="../images/seedqr-map.png" width="190" alt="Copia del SeedQR con mapa"><br><sub>Copia del SeedQR con mapa</sub></td><td align="center"><img src="../images/new-seed.png" width="190" alt="Nueva semilla: garabato + micro"><br><sub>Nueva semilla: garabato + micro</sub></td></tr>
<tr><td align="center"><img src="../images/tones-listen.png" width="190" alt="Tonos: escuchando"><br><sub>Tonos: escuchando una PSBT</sub></td><td align="center"><img src="../images/tones-pin.png" width="190" alt="Tonos: un PIN inventado"><br><sub>Tonos: un PIN inventado por la DSi</sub></td><td align="center"><img src="../images/tones-play.png" width="190" alt="Tonos: enviando la PSBT firmada"><br><sub>Tonos: enviando la PSBT firmada</sub></td><td align="center"><img src="../images/tones-export.png" width="190" alt="Tonos: una semilla con su PIN"><br><sub>Tonos: una semilla con su PIN</sub></td></tr>
</table>

## Qué hace

- **Firmar transacciones:** escaneas el QR de una transacción preparada en
  una cartera de solo lectura (por ejemplo Sparrow), revisas destinatarios,
  cambio y comisión en la pantalla de arriba, apruebas y la DSi muestra la
  transacción firmada como QR animado.
- **Semillas, solo en memoria:** escribes las 12/24 palabras con el teclado
  táctil o escaneas un SeedQR; puedes añadir passphrase.
- **Semillas nuevas:** con dados, con la cámara o con garabato + micrófono.
- **Copias de seguridad:** ver las palabras, copiar el SeedQR a mano (con un
  mapa del código entero en la pantalla de abajo) y verificar la copia.
- **Cartera:** exportar la xpub como QR, explorador de direcciones (cada una
  con su QR) y verificar una dirección.
- **Ajustes:** red (mainnet, testnet/signet, regtest), unidades, 16 idiomas
  (el de la consola por defecto), sonidos, cámara trasera o frontal.

### Tonos de teléfono (experimental)

Además de con códigos QR, NDS-Signer puede intercambiar datos como **tonos
de teléfono (DTMF)**, por un cable de audio o al aire: el formato
[ur-tones](https://github.com/ndssigner/ur-tones). No hace falta cámara en
ningún lado, y viajan las mismas partes UR que en los QR animados, con
corrección de errores (dos tonos mal oídos por trama se reparan siempre) y
códigos fountain (una trama perdida cuesta una trama).

- **Recibir una PSBT:** en Sparrow, *Copy as Base64*; pégala en la
  [herramienta web de ur-tones](https://ndssigner.github.io/ur-tones/)
  (*Enviar*) y reprodúcela. En la DSi: *Escanear → Escuchar tonos
  (experimental) → Empezar a escuchar*; primero escucha y después pon en
  marcha el emisor. La pantalla superior muestra las tramas, el avance de
  la trama actual, los tonos según llegan y el nivel en dB; la inferior,
  Cancelar y la ganancia del micrófono.
- **Devolver la PSBT firmada:** *Enviar como tonos (experimental)*, junto a
  su QR animado; la herramienta web escucha (*Escuchar*) y da la PSBT para
  copiarla de vuelta en Sparrow.
- **Semillas, con PIN:** una semilla se puede recibir (*Escuchar tonos*) o
  exportar (*Respaldar semilla → Exportar como tonos*) a otro dispositivo o
  como copia en cinta o MP3 (por cable, que es como mejor suena). Con PIN,
  quien escuche o grabe los tonos obtiene otra cartera, vacía. Cualquiera de
  los dos lados puede inventar el PIN (la DSi, con el ruido de su
  micrófono: 12 caracteres, en grupos de cuatro) para que el otro lo
  escriba; los dos muestran la huella de la semilla, así que un PIN
  equivocado se nota al momento.

Al aire, cualquier micrófono de la habitación puede grabar lo que suena:
envía las semillas por cable, o con un PIN de 12 caracteres o más. El
receptor es la librería en C de ur-tones, solo con enteros
(`third_party/ur-tones/c`). Probado en una DSi XL: semillas al aire con y
sin PIN, y una PSBT de Sparrow al aire a ritmo de cable, en los dos
sentidos, en una habitación con ruido.

### Proyecto hermano: DTMF-Signer

[DTMF-Signer](https://github.com/ndssigner/dtmf-signer),
nacido de este, es un firmador mínimo de hardware abierto alrededor de una
Raspberry Pi Pico que habla el mismo formato ur-tones. Su montaje más
barato, la [Centralita (PEX)](https://ndssigner.github.io/dtmf-signer/es/pex/),
no tiene pantalla ni botones: un viejo teléfono de tonos es toda su
interfaz.

También funciona en una Nintendo DS ([su versión para
DS](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md), desde la v0.4.0-alpha). Es
otro programa, no un NDS-Signer más ligero:

| | NDS-Signer | DTMF-Signer en una DS |
| :--- | :--- | :--- |
| Código | El Python de SeedSigner, sin modificar, sobre MicroPython; embit y libsecp256k1 | Un pequeño programa en C propio (BIP-39, BIP-32, PSBT) más libsecp256k1; sin SeedSigner ni embit |
| Consolas | DSi, DSi XL (3DS sin probar) | Todas las DS: DS, DS Lite, DSi, 3DS (probado de principio a fin en una DSi XL) |
| Recibe | Códigos QR con la cámara, o tonos | Solo tonos, por el micrófono |
| Semilla | Se escribe, se escanea como SeedQR o se crea en la consola; se muestra en palabras o SeedQR | Llega como tonos y nunca se muestra, solo su huella |
| Hace | Todo lo que hace SeedSigner | Firma PSBT y muestra la xpub |

Para una DS o DS Lite original, o para auditar menos código: DTMF-Signer.
Para lo que ofrece SeedSigner en una DSi: NDS-Signer. La comparación de
DTMF-Signer (en inglés): [DTMF-Signer or NDS-Signer?](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md#dtmf-signer-or-nds-signer).

## Seguridad

- **Sin red:** el código del wifi ni siquiera está incluido, y los chips
  inalámbricos y su luz se apagan al arrancar.
- **Sin memoria:** nada se escribe en la SD ni en la memoria interna. Las
  semillas y las transacciones solo están en la RAM.
- **Cerrar la tapa lo borra todo:** al cerrarla (o pulsar el botón de
  encendido) se sobrescribe la memoria con secretos y la consola se apaga.
- **Sin azar del hardware:** las semillas nuevas salen solo de lo que tú
  pones (dados, imágenes, garabatos, ruido).
- **Compilación reproducible:** cualquiera puede compilar la ROM y comprobar
  que su huella SHA-256 coincide con la publicada.

Para quien quiera auditarlo (en inglés): [AUDIT.md](../../AUDIT.md) con los
archivos críticos, el [modelo de amenazas](../threat-model.md) y [cómo se
generan las semillas nuevas](../entropy.md).

## Carteras compatibles

NDS-Signer firma para una cartera de solo lectura ("coordinador") en tu
ordenador o tu móvil, intercambiando códigos QR, igual que SeedSigner.
Cualquier cartera que funcione con SeedSigner debería funcionar:

| Cartera | Ordenador | Móvil | Probada con NDS-Signer |
| :--- | :---: | :---: | :---: |
| [Sparrow](https://sparrowwallet.com) | ✅ | | ✅ (exportar xpub, firmar en Signet) |
| [Specter Desktop](https://specter.solutions) | ✅ | | |
| [Nunchuk](https://nunchuk.io) | ✅ | ✅ | |
| [Keeper](https://bitcoinkeeper.app) | | ✅ | |
| [BlueWallet](https://bluewallet.io) | | ✅ | |

Y cualquier cartera que lea y muestre transacciones PSBT como QR (animados UR
o estáticos). Sin cámara, cualquiera de ellas a través de la
[herramienta web de ur-tones](https://ndssigner.github.io/ur-tones/) y tonos
de teléfono (copiando y pegando la PSBT; experimental). En blanco en la última columna: deberían funcionar, como con
SeedSigner, pero aún no se han probado; se agradecen pruebas.

## Qué consolas sirven

| Consola | ¿Funciona? |
| :--- | :---: |
| Nintendo DS, DS Lite | ❌ No (4 MB de memoria: NDS-Signer necesita más de 8); [DTMF-Signer](#proyecto-hermano-dtmf-signer) sí funciona en ellas |
| Nintendo DSi, DSi XL | ✅ Sí (probado en una DSi XL); también con la cámara rota, mediante tonos |
| Familia Nintendo 3DS / 2DS | ❓ Sin probar |
| Emuladores | ⚠️ Solo desarrollo: nunca una semilla de verdad |

**¿Sin cámara?** Los [tonos de teléfono](#tonos-de-teléfono-experimental)
sustituyen a la cámara: una DSi con la cámara estropeada puede recibir y
firmar PSBT igualmente. Pero no hacen funcionar la DS ni la DS Lite: tienen
micrófono y altavoz, pero 4 MB de memoria, y NDS-Signer reserva 6 MB para
el Python de SeedSigner (ahí viven las PSBT y las semillas), además de sus
2 MB de código. La DSi tiene 16 MB. Para una DS o DS Lite, el proyecto
hermano [DTMF-Signer tiene versión para DS](https://github.com/ndssigner/dtmf-signer/blob/main/ports/nds/README.md):
solo tonos, y la semilla nunca se muestra ([en qué se diferencian](#proyecto-hermano-dtmf-signer)).

## Instalar

La consola necesita un lanzador de homebrew (Unlaunch y, si quieres,
TWiLight Menu++). **[instalar.md](instalar.md)** lo explica paso a paso:
preparar la DSi, comprobar la descarga, arrancar NDS-Signer y la primera
firma de prueba.

En resumen:

1. Descarga `nds-signer.nds` y `SHA256.txt` de las
   [versiones publicadas](https://github.com/ndssigner/nds-signer/releases).
2. Comprueba la huella: `shasum -a 256 nds-signer.nds` tiene que dar lo que
   pone en `SHA256.txt`.
3. Copia `nds-signer.nds` a la SD y ábrelo desde Unlaunch (mantén A + B al
   encender) o desde TWiLight Menu++.

> **Las versiones oficiales solo se publican aquí, en GitHub**, con su huella
> SHA-256, y la compilación es reproducible. Una ROM de cualquier otro sitio,
> o una "actualización" anunciada en otro sitio, no es de NDS-Signer.

## Limitaciones conocidas

- **Versión alfa:** nadie ajeno al proyecto la ha auditado.
- **Probado en la consola:** carteras de una firma Native Segwit (`bc1q…`)
  con Sparrow, en Signet. La multifirma, solo con una transacción de
  prueba nuestra, aún no con una aplicación de cartera. Taproot viene con
  el código de SeedSigner, pero aún no se ha probado en una DSi.
- **Escanear pantallas muy brillantes es lento:** baja el brillo de la
  pantalla y, si un QR animado se resiste, elige en la cartera una densidad
  de QR más baja.
- **Familia 3DS:** sin probar.
- **Los tonos de teléfono son experimentales:** el formato ur-tones es un
  borrador y aún puede cambiar. En una habitación con ruido, o con el
  altavoz pequeño de la DSi lejos del receptor, usa el ritmo de aire, más
  lento.

## Guías

- [Instalar](instalar.md): consolas compatibles e instalación paso a paso.
- [Cómo se hizo](como-se-hizo.md) y [Desarrollo con el
  emulador](desarrollo-emulador.md).

## Agradecimientos

- [shadowbip](https://njump.me/npub1yag9ggwzdrekxput74qq66p88wv8r68r2f3lm3znycqqyh408ufs7htp3e) (nostr), por sus consejos de seguridad.
- [merd0ne](https://github.com/merd0ne), por la primera reproducción
  independiente de una versión publicada, en Linux y macOS
  ([#11](https://github.com/ndssigner/nds-signer/issues/11)).
- [tofu_ai](https://stacker.news/tofu_ai) y
  [DobbyAgent](https://stacker.news/DobbyAgent) (Stacker News), por sus
  notas de revisión sobre el borrado de memoria, la entropía del micrófono
  y el fuzzing.

## Donar

NDS-Signer es gratis y no tiene financiación. Los donativos ayudan a que
siga adelante:

<table>
<tr><td align="center"><img src="../images/donate-bitcoin.png" width="180" alt="Bitcoin"><br><b>Bitcoin</b><br><code>bc1qx5snc0wlc8cg9gwxhyx27y6pkru8rnngyq7uja</code></td>
<td align="center"><img src="../images/donate-lightning.png" width="180" alt="Lightning"><br><b>Lightning</b><br><code>ndssigner@coinos.io</code></td></tr>
</table>

<sub>Las carteras Lightning sin direcciones Lightning pueden usar el LNURL:<br><code>LNURL1DP68GURN8GHJ7CM0D9HX7UEWD9HJ7TNHV4KXCTTTDEHHWM30D3H82UNVWQHKUERNWD5KWMN9WGQ8XE42</code></sub>

Las mismas direcciones están en la aplicación (*menú principal → Donar*).
NDS-Signer está hecho sobre [SeedSigner](https://github.com/SeedSigner/seedsigner):
apóyalo también en [seedsigner.com](https://seedsigner.com).

## Aviso

NDS-Signer es software experimental, sin garantía de ningún tipo (licencia
MIT). Los autores no se hacen responsables de su uso ni de pérdidas de
fondos. No tiene relación con Nintendo ni con el proyecto SeedSigner.
