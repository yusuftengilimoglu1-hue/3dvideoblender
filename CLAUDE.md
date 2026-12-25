# 3dvideoblender: kurulum

Blender ile 3D video üretimi: sahne ve önizleme yerelde `bpy` ile, asıl render Google Colab GPU'sunda, ses ElevenLabs ile yapılır.

Komutlar Linux içindir ve depo kökünden çalıştırılır. Bulut oturumlarında makine her seferinde sıfırlanır; görev hangi aracı gerektiriyorsa önce onun adımını uygula. Adımlar birbirinden bağımsızdır, paralel kurulabilir.

Ön koşul: `uv` (`uv --version`). Yoksa: `curl -LsSf https://astral.sh/uv/install.sh | sh`

## 1. Google Colab CLI

Doğru paket `google-colab-cli`, komutu `colab`. PyPI'daki `colab-cli` başka bir projedir, onu kurma. Windows desteklenmez (WSL kullan).

```bash
uv tool install google-colab-cli --with keyrings.alt
export PATH="$HOME/.local/bin:$PATH"
colab version
```

`keyrings.alt`, işletim sistemi anahtarlığı olmayan makinelerde (bulut oturumu, konteyner) gerekir; olmazsa giriş kaydedilmez ve her komut yeniden kod ister. Girişi düz metin olarak saklar. Kendi masaüstünde `--with keyrings.alt` kısmını çıkar.

Giriş (kullanıcı yapar):

1. `colab usage` çalıştır, ekrana bir Google bağlantısı gelir.
2. Kullanıcı bağlantıyı açıp onaylar, Google'ın verdiği kodu aynı komutun beklediği satıra girer. Komut kod girilene kadar açık kalmalı; yeniden başlatılırsa eski kod geçmez.
3. `colab usage` kalan işlem birimini gösteriyorsa giriş tamamdır.

`colab auth` CLI girişi değildir, sanal makineye Google Cloud yetkisi verir.

GPU kullanımı işlem birimi harcar. Yalnızca kullanıcı render istediğinde oturum aç, aynı anda tek oturum tut. GPU sırası: G4, A100, L4.

```text
colab new -s render --gpu G4
colab exec -s render -f render.py
colab download -s render /content/cikti.mp4 ./cikti.mp4
colab stop -s render      # iş bitince ya da hata alınca mutlaka
colab sessions            # açık oturum kalmadığını doğrula
colab usage               # kalan birimi bildir
colab logout              # kayıtlı Google girişini sil
```

Ayrıntılı kullanım: `colab skill`

## 2. ElevenLabs MCP

**Bulut oturumu (claude.ai/code):** claude.ai'de Ayarlar > Bağlayıcılar bölümünden ElevenLabs'i bağla, sonra yeni oturum aç. Terminal komutu gerekmez. `mcp__Elevenlabs_MCP__*` araçları görünüyorsa kurulum zaten tamamdır.

**Kendi bilgisayarındaki Claude Code:**

```bash
claude mcp add --transport http elevenlabs https://api.elevenlabs.io/v1/mcp
claude mcp list
```

Ardından Claude Code içinde `/mcp` yaz, `elevenlabs`'i seç ve tarayıcıda giriş yap. API anahtarı gerekmez.

Üretimler kredi harcar: yalnızca istendiğinde, `generations_count=1` ile üret. Başlamış bir üretimi tekrarlama, durumunu sorgula.

## 3. Blender

Bu projede Blender MCP kullanılmaz; Blender Python (`bpy`) ile arayüzsüz çalışır.

### 3a. `bpy` modülü (sahne kurma ve önizleme)

`bpy` 5.3.1 yalnızca Python 3.13 ile çalışır.

```bash
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python bpy==5.3.1
.venv/bin/python -c "import bpy; print(bpy.app.version_string)"
```

EEVEE, ekran kartı olmayan makinede şu kütüphaneler olmadan çöker (Ubuntu/Debian; root değilsen `sudo` ekle):

```bash
apt-get update -qq
apt-get install -y -qq libegl1 libgl1 libvulkan1 mesa-vulkan-drivers libxkbcommon0
```

Betikte render'dan önce: `bpy.context.preferences.system.gpu_backend = "VULKAN"`. Bu ortamda EEVEE işlemciyle çalışır ve yavaştır; önizlemede düşük çözünürlük kullan.

### 3b. Tam Blender uygulaması

`blender` komutu ya da arayüz gerektiğinde. İndirme yaklaşık 400 MB.

```bash
V=5.3.1
F="blender-$V-linux-x64.tar.xz"
URL="https://download.blender.org/release/Blender${V%.*}"
mkdir -p "$HOME/blender" && cd "$HOME/blender"
curl -fSLO "$URL/$F"
curl -fSLO "$URL/blender-$V.sha256"
sha256sum -c --ignore-missing "blender-$V.sha256" && tar -xJf "$F" && rm "$F"
"$HOME/blender/blender-$V-linux-x64/blender" --background --version
```

Windows ve macOS: <https://www.blender.org/download/>. Yerelde ve Colab'da aynı Blender sürümünü kullan.

## 4. Blender skill'i: `arjun988/blender-skills`

GitHub'da en çok yıldız alan Blender Claude skill'i: 9.566 yıldız (25 Aralık 2026), 95 skill, MIT lisansı. Güncel sıralama:

```text
gh api -X GET search/repositories -f q="blender skill" -f sort=stars --jq '.items[:5][] | "\(.stargazers_count) \(.full_name)"'
```

`ahujasid/mcp-for-blender` daha çok yıldızlıdır ama skill değil, MCP sunucusudur.

```bash
TMP="$(mktemp -d)"
git clone --depth 1 https://github.com/arjun988/blender-skills.git "$TMP/blender-skills"
mkdir -p .claude/skills
cp -r "$TMP/blender-skills/.claude/skills/." .claude/skills/
ls .claude/skills/*/SKILL.md | wc -l
```

Son komut 95 civarı bir sayı vermeli. Sonra Claude Code'u yeniden başlat. Yeniden başlatılamıyorsa `.claude/skills/blender-director/SKILL.md` dosyasını doğrudan oku; diğer skill'lere o yönlendirir.

- Yalnızca `.claude/skills` klasörünü kopyala. Deponun `.mcp.json` dosyası Blender MCP'yi açar, alma.
- Skill metinleri "MCP ile çalıştır" der. Bu projede o adımları `bpy` betiği olarak yaz; ekran görüntüsü yerine düşük çözünürlüklü render al.
- `meshy-3d` skill'i ücretli Meshy API'sini kullanır; kullanıcı istemedikçe çalıştırma.
