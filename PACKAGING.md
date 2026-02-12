# Packaging Guide for Angente AI (.deb / APT)

Questa guida spiega come creare un pacchetto `.deb` installabile su Debian/Ubuntu e come distribuirlo.

## 📦 Creare il pacchetto .deb

Abbiamo creato uno script automatico che impacchetta il codice sorgente in un `.deb` leggero.

Il pacchetto installa:
- Il codice sorgente in `/opt/overlay-mic`
- Un lanciatore in `/usr/bin/overlay-mic`
- Le dipendenze di sistema necessarie (`python3`, `xdotool`, ecc.)

**Nota**: Le dipendenze pesanti (PyTorch, CUDA) vengono scaricate e configurate automaticamente al primo avvio dell'utente, per mantenere il pacchetto `.deb` piccolo e veloce da installare.

### Comando di Build

```bash
./scripts/build_deb.sh
```

Questo genererà un file `overlay-mic_0.1.0_all.deb` nella root del progetto.

### Installazione Manuale

Puoi installare il pacchetto generato con:

```bash
sudo apt install ./overlay-mic_0.1.0_all.deb
```

## 🌍 Creare un Repository APT (PPA)

Per permettere agli utenti di installare con `apt install overlay-mic`, hai due opzioni principali:

### Opzione 1: GitHub Release (Semplice)
Carica il file `.deb` nelle "Releases" di GitHub. Gli utenti scaricano e installano manualmente.

### Opzione 2: PPA su Launchpad (Ufficiale Ubuntu)
Questo è il metodo standard per Ubuntu.

1.  Crea un account su [Launchpad.net](https://launchpad.net/).
2.  Registra una chiave GPG: `gpg --gen-key`.
3.  Crea un pacchetto sorgente (`debuild -S`).
4.  Carica su Launchpad con `dput`.

### Opzione 3: Repository Semplice (GitHub Pages)
Puoi hostare un repo APT statico su GitHub Pages.

1.  Installa `reprepro`: `sudo apt install reprepro`.
2.  Crea una cartella `apt-repo` nel tuo progetto.
3.  Configura `conf/distributions`.
4.  Aggiungi il deb: `reprepro -b apt-repo includedeb noble overlay-mic_0.1.0_all.deb`.
5.  Pubblica la cartella su GitHub Pages.
6.  Gli utenti aggiungono il tuo URL alle loro sorgenti APT.

## 🔄 Aggiornamenti

Quando aggiorni il codice:
1.  Modifica la versione in `packaging/DEBIAN/control`.
2.  Esegui `./scripts/build_deb.sh`.
3.  Distribuisci il nuovo `.deb`.
