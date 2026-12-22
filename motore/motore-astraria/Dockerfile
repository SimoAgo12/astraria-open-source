# =============================================================================
#  Motore di Astraria — Siderea · creato da SimoAgo12
#
#  Costruisce il motore dei documenti di Astraria DAL CODICE SORGENTE open source
#  (Collabora Online + motore basato su LibreOffice Technology, licenza MPL 2.0 / LGPL),
#  senza programmi già compilati da altri e senza il tema e i marchi di Collabora:
#  · nome del prodotto «Astraria» (anche dentro il motore: finestre, messaggi e il campo
#    «Applicazione» dei file salvati), fornitore «Siderea»
#  · interfaccia nelle 31 lingue di Astraria (traduzioni ufficiali di LibreOffice/Collabora)
#  · dizionari per il controllo ortografico di tutte quelle lingue (dizionari di LibreOffice,
#    dentro il motore: funzionano anche senza internet)
#  · immagini del marchio Siderea (cartella marchio/) al posto di quelle di Collabora
#  Si basa su docker/from-source del ramo ufficiale distro/collabora/co-26.04.
# =============================================================================

# ---------- 1. costruzione ----------
FROM ubuntu:24.04 AS costruzione

# la versione del sorgente: un'etichetta di rilascio stabile (uguale per motore e traduzioni)
ARG ETICHETTA=cp-26.04.6-4
ARG SORGENTE=https://gerrit.collaboraoffice.com/online
ARG TRADUZIONI=https://gerrit.collaboraoffice.com/translations
ARG NOME_APP=Astraria
ARG FORNITORE=Siderea
ARG SITO=https://simoago12.it
# i dizionari (Hunspell, sillabazione, sinonimi): quelli ufficiali di LibreOffice
ARG DIZIONARI=https://github.com/LibreOffice/dictionaries
# le lingue dell'interfaccia (codici di LibreOffice). Lo spagnolo è uno solo (Spagna e America Latina
# hanno lo stesso menu; cambiano i dizionari). Il finlandese ha il menu ma non un dizionario Hunspell.
ARG LINGUE="it en-US en-GB de fr es nl pt pt-BR tr pl ru uk cs sv da nb fi hu ro el id vi th hi ar he ja zh-CN zh-TW ko"

ENV DEBIAN_FRONTEND=noninteractive TZ=Etc/UTC
RUN apt-get update && apt-get -y install \
      libpng16-16 fontconfig adduser cpio tzdata findutils nano libcap2-bin openssl openssh-client \
      libxcb-shm0 libxcb-render0 libxrender1 libxext6 \
      python3-polib python3-lxml libcap-dev libpam-dev libzstd-dev libpng-dev libcppunit-dev \
      wget git build-essential libtool pkg-config rsync curl ca-certificates \
      zip ccache autoconf automake gperf nasm xsltproc flex bison uuid-dev ninja-build lsb-release \
    && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://deb.nodesource.com/setup_20.x -o /tmp/node.sh && bash /tmp/node.sh && apt-get install -y nodejs && rm -rf /var/lib/apt/lists/*

WORKDIR /build
# le immagini del marchio dentro il motore (schermata iniziale, «Informazioni»): Siderea, non Collabora
COPY marchio /build/marchio
RUN git clone --depth=1 --branch "$ETICHETTA" "$SORGENTE" online \
 && git clone --depth=1 --branch "$ETICHETTA" "$TRADUZIONI" online/engine/translations
# dizionari: se il sorgente non li porta (o ne porta pochi), metto quelli completi di LibreOffice
RUN d=online/engine/dictionaries; \
    if [ ! -d "$d/it_IT" ] || [ ! -d "$d/de" ] || [ ! -d "$d/ru_RU" ]; then \
      rm -rf "$d" && git clone --depth=1 "$DIZIONARI" "$d"; \
    fi; \
    ls "$d" | tr '\n' ' '; echo

# il motore: dal sorgente, con il nostro nome e le lingue che servono
RUN cd online/engine \
 && ./autogen.sh --with-distro=CPLinux-LOKit --disable-epm --without-package-format --disable-symbols \
      --with-lang="$LINGUE" --with-myspell-dicts --without-help --with-vendor="$FORNITORE" --with-branding=/build/marchio \
      --with-product-name="$NOME_APP" \
 && make \
 && mkdir -p /build/instdir/opt \
 && cp -a instdir /build/instdir/opt/collaboraoffice \
 && chmod -R a+rX /build/instdir/opt/collaboraoffice \
 && echo "Dizionari nel motore:" && ls /build/instdir/opt/collaboraoffice/share/extensions | tr '\n' ' ' && echo \
 && for x in dict-it dict-en dict-de dict-fr dict-es dict-ru dict-ar; do \
      [ -d "/build/instdir/opt/collaboraoffice/share/extensions/$x" ] || { echo "ERRORE: manca il dizionario $x"; exit 1; }; done

# il server dei documenti (coolwsd) e l'interfaccia: nome «Astraria», fornitore «Siderea»
# Il «codice versione» degli indirizzi (/browser/<codice>/cool.html) deve essere esadecimale:
# il server riconosce i propri indirizzi solo così. Lo scrivo io dal sorgente (dist_git_hash),
# senza dipendere da git dentro configure; se non c'è, uno fisso esadecimale.
RUN cd online \
 && h=$(git rev-parse --short=10 HEAD 2>/dev/null || true) \
 && case "$h" in ""|*[!0-9a-f]*) h=a57a12a260 ;; esac \
 && echo "$h" > dist_git_hash && echo "Codice versione: $h"
RUN cd online \
 && ./autogen.sh \
 && ./configure --prefix=/usr --sysconfdir=/etc --localstatedir=/var --disable-tests --enable-silent-rules \
      --with-lokit-path=/build/online/engine/include --with-lo-path=/opt/collaboraoffice --with-lo-builddir=/build/online/engine \
      --with-app-name="$NOME_APP" --with-vendor="$FORNITORE" --with-info-url="$SITO" \
 && grep -E 'COOLWSD_VERSION_HASH "[0-9a-f]+"' config.h \
 || { echo "ERRORE: codice versione non esadecimale in config.h"; grep COOLWSD_VERSION_HASH config.h; exit 1; } \
 && make -j "$(nproc)" \
 && DESTDIR=/build/instdir make install
# Il tema di Collabora (online-branding) è in un loro archivio privato: qui non c'è e non si usa.
# (se l'interfaccia installa un branding.css di serie, è vuoto o neutro: lo segnalo soltanto)
RUN f=/build/instdir/usr/share/coolwsd/browser/dist/branding.css; \
    if [ -e "$f" ]; then echo "Nota: branding.css presente ($(wc -c < "$f") byte)"; grep -ci collabora "$f" || true; fi

# ---------- 2. immagine finale (come docker/from-source/Ubuntu del ramo 26.04) ----------
FROM ubuntu:24.04
ARG ETICHETTA=cp-26.04.6-4
ARG VERSIONE=1.1.0
ENV LC_CTYPE=C.UTF-8
RUN apt-get update && apt-get -y install --no-install-recommends \
      libpng16-16 fontconfig adduser cpio tzdata findutils nano libcap2-bin openssl openssh-client \
      libxcb-shm0 libxcb-render0 libxrender1 libxext6 ca-certificates \
      fonts-wqy-zenhei fonts-wqy-microhei fonts-droid-fallback fonts-noto-cjk \
      fonts-dejavu fonts-liberation fonts-liberation2 fonts-crosextra-carlito fonts-crosextra-caladea fonts-noto-core \
      hunspell-it hunspell-en-us hyphen-it mythes-it \
    && rm -rf /var/lib/apt/lists/*

COPY --from=costruzione /build/instdir /

RUN setcap cap_fowner,cap_chown,cap_sys_chroot=ep /usr/bin/coolforkit-caps && \
    setcap cap_sys_admin=ep /usr/bin/coolmount && \
    adduser --quiet --system --group --home /opt/cool cool && \
    rm -rf /opt/cool && \
    mkdir -p /opt/cool/child-roots /opt/cool/cache && \
    coolwsd-systemplate-setup /opt/cool/systemplate /opt/collaboraoffice >/dev/null 2>&1 && \
    touch /var/log/coolwsd.log && \
    chown cool:cool /var/log/coolwsd.log && \
    chown -R cool:cool /opt/ && \
    chown -R cool:cool /etc/coolwsd && \
    chmod g+w /etc/passwd && \
    mkdir -p /usr/share/doc/astraria-motore && \
    printf '%s\n' \
      "Motore di Astraria $VERSIONE — Siderea, creato da SimoAgo12" \
      "Software open source: licenza Mozilla Public License 2.0 (MPL 2.0) e, per alcune parti, LGPL;" \
      "i componenti hanno le loro licenze open source (vedi /opt/collaboraoffice/LICENSE*)." \
      "Basato su LibreOffice Technology e sul progetto Collabora Online." \
      "Sorgente: https://gerrit.collaboraoffice.com/online etichetta $ETICHETTA," \
      "con le modifiche di Astraria nel kit qui accanto (kit/) e su https://github.com/simoago12/astraria-motore." \
      "Pacchetti di Ubuntu inclusi: pacchetti-ubuntu.txt (sorgenti su https://launchpad.net/ubuntu)." \
      "Collabora e LibreOffice sono marchi dei rispettivi titolari: questo motore non è affiliato a loro." \
      > /usr/share/doc/astraria-motore/LEGGIMI.txt && \
    dpkg-query -W -f='${Package} ${Version}\n' > /usr/share/doc/astraria-motore/pacchetti-ubuntu.txt

# il sorgente delle modifiche di Astraria dentro il motore stesso (licenza MPL 2.0, file LICENSE)
COPY Dockerfile costruisci.sh LEGGIMI.md LICENSE /usr/share/doc/astraria-motore/kit/
COPY marchio /usr/share/doc/astraria-motore/kit/marchio

LABEL org.opencontainers.image.title="Motore di Astraria" \
      org.opencontainers.image.vendor="Siderea" \
      org.opencontainers.image.version="$VERSIONE" \
      org.opencontainers.image.licenses="MPL-2.0" \
      org.opencontainers.image.source="https://github.com/simoago12/astraria-motore"

EXPOSE 9980
USER 100
ENTRYPOINT ["/usr/bin/coolwsd", "--use-env-vars", \
            "--o:sys_template_path=/opt/cool/systemplate", "--o:child_root_path=/opt/cool/child-roots", \
            "--o:file_server_root_path=/usr/share/coolwsd", "--o:cache_files.path=/opt/cool/cache", \
            "--o:logging.color=false", "--o:stop_on_config_change=true"]
