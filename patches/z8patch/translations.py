"""Menu texts of the toolkit in every language of the Z8 menus.

The builder writes these texts and contract.py compares a finished image with them.  They follow the words Nikon
uses for the neighbouring items (Continuous high-speed, Video file type).
"""
LANGUAGES = 36
JAPANESE = (0, 25, 26, 28, 29, 30, 31, 35)      # slot 0 and the unused slots, which hold Japanese text in stock

# language: (Extended high-speed, SDR file format, File format, Uncropped RAW, About NFP, (Video, Photo, RAW Pre))
MENU = {
    0: ('高速連続撮影の拡張', 'SDRファイル形式', 'ファイル形式', 'RAWクロップなし',
        'NFPについて', ('動画', '静止画', 'RAWプリ')),
    1: ('Extended high-speed', 'SDR file format', 'File format', 'Uncropped RAW',
        'About NFP', ('Video', 'Photo', 'RAW Pre')),
    2: ('Erw. Serienaufnahme schnell', 'SDR-Dateiformat', 'Dateiformat', 'RAW ohne Beschnitt',
        'Über NFP', ('Video', 'Foto', 'RAW Pre')),
    3: ('Haute vitesse étendue', 'Format de fichier SDR', 'Format de fichier', 'RAW non recadré',
        'À propos de NFP', ('Vidéo', 'Photo', 'RAW Pré')),
    4: ('Alta velocidad extendida', 'Formato de archivo SDR', 'Formato de archivo', 'RAW sin recortar',
        'Acerca de NFP', ('Vídeo', 'Foto', 'RAW Pre')),
    5: ('Alta velocità estesa', 'Formato file SDR', 'Formato file', 'RAW non ritagliato',
        'Informazioni su NFP', ('Video', 'Foto', 'RAW Pre')),
    6: ('Utökad snabb serietagning', 'SDR-filformat', 'Filformat', 'Obeskuren RAW',
        'Om NFP', ('Film', 'Foto', 'RAW Pre')),
    7: ('Uitgebreide hoge snelheid', 'SDR-bestandsindeling', 'Bestandsindeling', 'RAW zonder uitsnede',
        'Over NFP', ('Video', 'Foto', 'RAW Pre')),
    8: ('扩展高速连拍', 'SDR文件格式', '文件格式', 'RAW不裁切',
        '关于NFP', ('视频', '照片', 'RAW 预拍')),
    9: ('延伸高速連拍', 'SDR檔案格式', '檔案格式', 'RAW不裁剪',
        '關於NFP', ('短片', '相片', 'RAW 預拍')),
    10: ('확장 고속 연속 촬영', 'SDR 파일 형식', '파일 형식', 'RAW 크롭 안 함',
        'NFP 정보', ('동영상', '사진', 'RAW Pre')),
    11: ('Расширенный высокоскор.', 'Формат файла SDR', 'Формат файла', 'RAW без кадрирования',
        'О NFP', ('Видео', 'Фото', 'RAW Pre')),
    12: ('ความเร็วสูงเพิ่มเติม', 'รูปแบบไฟล์ SDR', 'รูปแบบไฟล์', 'RAW แบบไม่ตัดภาพ',
        'เกี่ยวกับ NFP', ('วิดีโอ', 'ภาพถ่าย', 'RAW Pre')),
    13: ('Kec. tinggi diperpanjang', 'Format file SDR', 'Format file', 'RAW tanpa potong',
        'Tentang NFP', ('Film', 'Foto', 'RAW Pre')),
    14: ('Alta velocidade alargada', 'Formato de ficheiro SDR', 'Formato de ficheiro', 'RAW sem recorte',
        'Acerca do NFP', ('Filmagem', 'Foto', 'RAW Pre')),
    15: ('Rozszerzone szybkie seryjne', 'Format pliku SDR', 'Format pliku', 'RAW bez przycinania',
        'O NFP', ('Video', 'Foto', 'RAW Pre')),
    16: ('Laajennettu nopea sarjakuvaus', 'SDR-tiedostomuoto', 'Tiedostomuoto', 'Rajaamaton RAW',
        'Tietoja: NFP', ('Video', 'Kuva', 'RAW Pre')),
    17: ('Udvidet høj hastighed', 'SDR-filformat', 'Filformat', 'Ubeskåret RAW',
        'Om NFP', ('Video', 'Foto', 'RAW Pre')),
    18: ('Utvidet høy hastighet', 'SDR-filformat', 'Filformat', 'Ubeskåret RAW',
        'Om NFP', ('Film', 'Foto', 'RAW Pre')),
    19: ('Rozšířené rychlé snímání', 'Formát souboru SDR', 'Formát souboru', 'RAW bez oříznutí',
        'O NFP', ('Video', 'Foto', 'RAW Pre')),
    20: ('Genişletilmiş yüksek hız', 'SDR dosya biçimi', 'Dosya biçimi', 'Kırpılmamış RAW',
        'NFP hakkında', ('Video', 'Foto', 'RAW Pre')),
    21: ('Kiterjesztett gyors sorozat', 'SDR-fájlformátum', 'Fájlformátum', 'RAW vágás nélkül',
        'Az NFP névjegye', ('Videó', 'Fotó', 'RAW Pre')),
    22: ('Εκτεταμένη υψηλή ταχύτητα', 'Μορφή αρχείου SDR', 'Μορφή αρχείου', 'RAW χωρίς περικοπή',
        'Σχετικά με το NFP', ('Video', 'Φωτό', 'RAW Pre')),
    23: ('Viteză ridicată extinsă', 'Format fişier SDR', 'Format fişier', 'RAW nedecupat',
        'Despre NFP', ('Video', 'Foto', 'RAW Pre')),
    24: ('Розширений високошвид.', 'Формат файлу SDR', 'Формат файлу', 'RAW без обтинання',
        'Про NFP', ('Відео', 'Фото', 'RAW Pre')),
    27: ('विस्तारित उच्च गति', 'SDR फ़ाइल प्रारूप', 'फ़ाइल प्रारूप', 'बिना क्रॉप RAW',
        'NFP के बारे में', ('वीडियो', 'फ़ोटो', 'RAW Pre')),
    32: ('Разширена висока скорост', 'Файлов формат SDR', 'Файлов формат', 'RAW без изрязване',
        'За NFP', ('Филм', 'Снимки', 'RAW Pre')),
    33: ('Proširena velika brzina', 'Format datoteke SDR', 'Format datoteke', 'RAW bez isecanja',
        'O NFP-u', ('Film', 'Foto', 'RAW Pre')),
    34: ('سرعة عالية ممتدة', 'صيغة ملف SDR', 'صيغة الملف', 'صورة RAW بدون قص',
        'حول NFP', ('فيلم', 'صور', 'RAW Pre')),
}

# Languages for which the Log and anamorphic groups had no text of their own.
LOG_SETTINGS = {12: 'การตั้งค่า Log', 27: 'Log सेटिंग', 34: 'إعدادات Log'}
DESQUEEZE = {12: 'การแสดงผลแบบอะนามอร์ฟิก', 27: 'एनामॉर्फिक प्रदर्शन', 34: 'عرض أنامورفي'}


def slot(language):
    return 0 if language in JAPANESE else language


def text(language, field):
    return MENU[slot(language)][field]


HIGH_SPEED, SDR_FORMAT, FILE_FORMAT, UNCROPPED, ABOUT, GROUPS = range(6)
