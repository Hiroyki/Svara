"""Worker yt-dlp yang nyala terus (dijalanin pakai Python bawaan yt-dlp).

Baca satu baris JSON {"vid": "..."} dari stdin, balas satu baris JSON berisi URL audio.
Karena prosesnya nggak mati, resolve lagu berikutnya cuma ~1 detik, bukan 4.

Di Android nggak bisa bikin proses Python baru, jadi server.py ngimpor modul ini
dan manggil make_ydl() + resolve() langsung di thread-nya sendiri.
"""
import contextlib
import json
import os
import sys

import yt_dlp

# Cuma format yang bisa dialirin langsung (https). Format HLS/m3u8 bikin lagu "gagal diputar"
# karena yang kekirim ke pemutar cuma daftar potongan, bukan audionya.
AUDIO_FORMAT = 'bestaudio[ext=m4a][protocol^=http]/bestaudio[protocol^=http]'
REPLY = '@@svara '

# Urutan client YouTube yang dicoba. visionos paling cepat & nggak butuh JS/PO token, tapi ada lagu
# yang ditolak di sana (dulu langsung "gagal diputar"). Client "web" butuh PO token, jadi nggak dipakai.
CLIENTS_JS = [['visionos'], ['tv_samsung', 'tv', 'ios_producer'], None]
CLIENTS_NO_JS = [['visionos'], ['ios_producer', 'android_vr'], None]


def make_ydl(clients=('visionos',)):
    opts = {
        'quiet': True,
        'no_warnings': True,
        'noprogress': True,
        'noplaylist': True,
        'format': AUDIO_FORMAT,
    }
    if clients:
        opts['extractor_args'] = {'youtube': {'player_client': list(clients)}}
    if os.environ.get('PUTAR_COOKIES'):
        # Pakai login: client bawaan yt-dlp buat akun (visionos & co nggak dukung cookies)
        opts['cookiesfrombrowser'] = (os.environ['PUTAR_COOKIES'],)
        opts.pop('extractor_args', None)
    return yt_dlp.YoutubeDL(opts)


class Ladder:
    """Beberapa YoutubeDL dengan client beda. Kalau client pertama nolak lagunya, coba yang berikutnya."""

    def __init__(self):
        plan = CLIENTS_NO_JS if os.environ.get('PUTAR_NO_JS') else CLIENTS_JS
        if os.environ.get('PUTAR_COOKIES'):
            plan = [None]
        self.plan = plan
        self.ydls = {}

    def get(self, i):
        if i not in self.ydls:
            self.ydls[i] = make_ydl(self.plan[i])
        return self.ydls[i]


def videos(info):
    """Stream video-only H.264 per resolusi (diputar barengan audio yang udah ada)."""
    best = {}
    for f in info.get('formats') or []:
        h = f.get('height')
        if h not in (360, 480, 720, 1080) or f.get('acodec') not in ('none', None):
            continue
        if not str(f.get('vcodec', '')).startswith('avc1') or not str(f.get('protocol', '')).startswith('http'):
            continue
        if h not in best or (f.get('tbr') or 0) > (best[h].get('tbr') or 0):
            best[h] = f
    return {str(h): {'url': f['url'], 'headers': f.get('http_headers') or {}, 'size': f.get('filesize') or 0, 'tbr': f.get('tbr') or 0}
            for h, f in best.items()}


def resolve_one(ydl, url):
    info = ydl.extract_info(url, download=False)
    if not str(info.get('protocol') or '').startswith('http') or not info.get('url'):
        raise yt_dlp.utils.DownloadError('format audio langsung nggak tersedia')
    return {
        'ok': True,
        'url': info['url'],
        'headers': info.get('http_headers') or {},
        'ext': info.get('ext') or 'm4a',
        'size': info.get('filesize') or info.get('filesize_approx') or 0,
        'duration': info.get('duration') or 0,
        'videos': videos(info),
    }


def short(e):
    return str(e).strip().splitlines()[-1] if str(e).strip() else 'yt-dlp gagal'


# Error yang pasti sama di client mana pun: nggak usah buang waktu nyoba yang lain
FINAL = ('confirm you’re not a bot', "confirm you're not a bot", 'Private video', 'has been removed', 'account associated')


def resolve(ydl, vid):
    """`ydl` boleh satu YoutubeDL (cara lama) atau Ladder (nyoba beberapa client)."""
    urls = (f'https://music.youtube.com/watch?v={vid}', f'https://www.youtube.com/watch?v={vid}')
    if not isinstance(ydl, Ladder):
        try:
            return resolve_one(ydl, urls[0])
        except Exception as e:
            return {'ok': False, 'error': short(e)}
    first = None
    for i in range(len(ydl.plan)):
        # Client terakhir (bawaan yt-dlp) juga dicoba pakai URL youtube.com biasa
        for url in (urls if i == len(ydl.plan) - 1 else urls[:1]):
            try:
                return resolve_one(ydl.get(i), url)
            except Exception as e:
                first = first or short(e)
                if any(k in str(e) for k in FINAL):
                    return {'ok': False, 'error': short(e)}
    return {'ok': False, 'error': first or 'yt-dlp gagal'}


if __name__ == '__main__':
    out_fp = sys.stdout
    ladder = Ladder()
    for line in sys.stdin:
        try:
            # Apa pun yang dicetak yt-dlp ke stdout dibelokin ke stderr, biar nggak ngerusak balasan
            with contextlib.redirect_stdout(sys.stderr):
                out = resolve(ladder, json.loads(line)['vid'])
        except Exception as e:
            out = {'ok': False, 'error': str(e) or 'request rusak'}
        out_fp.write(REPLY + json.dumps(out) + '\n')
        out_fp.flush()
