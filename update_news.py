import urllib.request
import xml.etree.ElementTree as ET
import re

# مصادر الأخبار للألعاب المختلفة (جلب تلقائي)
sources = {
    "Roblox": "https://blog.roblox.com/feed/",
    "Fortnite": "https://www.polygon.com/rss/fortnite/index.xml",
    "Minecraft": "https://www.minecraft.net/en-us/feeds/community.xml"
}

news_html = ""

for game, url in sources.items():
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            xml_data = response.read()
        
        root = ET.fromstring(xml_data)
        items = root.findall('.//item') or root.findall('.//{http://www.w3.org/2005/Atom}entry')
        
        if items:
            item = items[0] # سحب أحدث خبر من كل لعبة
            
            title_elem = item.find('title') or item.find('{http://www.w3.org/2005/Atom}title')
            link_elem = item.find('link') or item.find('{http://www.w3.org/2005/Atom}link')
            
            title = title_elem.text if title_elem is not None else f"تحديث جديد في {game}"
            
            if link_elem is not None:
                link = link_elem.text if link_elem.text else link_elem.attrib.get('href', '#')
            else:
                link = "#"
                
            desc_elem = item.find('description') or item.find('{http://www.w3.org/2005/Atom}summary')
            desc = desc_elem.text if desc_elem is not None else "اضغط على الرابط لقراءة تفاصيل التحديث بالكامل."
            desc = re.sub('<[^<]+?>', '', desc)[:180] + "..." # تنظيف نصوص الـ HTML وتلخيصها
            
            news_html += f'''
            <article class="news-card">
                <div class="news-content">
                    <div class="news-meta">تحديث تلقائي | قسم: {game}</div>
                    <h2><a href="{link}" target="_blank" style="color: #fff; text-decoration: none;">{title}</a></h2>
                    <p>{desc}</p>
                </div>
            </article>
            '''
    except Exception as e:
        print(f"خطأ في جلب أخبار {game}: {e}")

# تحديث ملف الـ HTML وإدخال الأخبار الجديدة
try:
    with open("index.html", "r", encoding="utf-8") as f:
        html_file_content = f.read()

    pattern = r".*?"
    replacement = f"\\n{news_html}\\n"
    
    updated_content = re.sub(pattern, replacement, html_file_content, flags=re.DOTALL)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(updated_content)
    print("تم تحديث الموقع بنجاح!")
except Exception as e:
    print(f"فشل تحديث ملف HTML: {e}")
