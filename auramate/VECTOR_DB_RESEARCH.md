# Vector Database Araştırması

AuraMate projesi için embedding çözümü olarak çok dilli destek sağlayan `paraphrase-multilingual-mpnet-base-v2` modeli (768 boyutlu vektörler) kullanılacaktır. Şu anda yerel olarak ChromaDB kullanılmaktadır, ancak ileride üretime (production) geçerken hangi vektör veritabanının seçilmesi gerektiği aşağıda karşılaştırılmıştır.

## 1. Pinecone
Pinecone tamamen yönetilen, sunucusuz (serverless) bir vektör veri tabanıdır.

- **Avantajları:** Kurulum ve altyapı yönetimi gerektirmez. Milyarlarca vektörde dahi inanılmaz hızlı arama yapar. Ücretsiz (Starter) tier'ı yaklaşık 100,000 vektöre kadar destekler (bu, binlerce kozmetik yorumu için yeterlidir).
- **Dezavantajları:** Açık kaynak değildir. Localde çalıştırılamaz, geliştirme sırasında her zaman internet bağlantısı gerektirir. Ücretsiz planı sadece 1 adet index açmanıza izin verir.
- **Önerilen Durum:** AuraMate sunucu üzerinde yayınlandığında ve yüz binlerce ürün yorumu eklendiğinde, hiçbir devops yükü yaşamadan hızlı çözüm almak için idealdir. 

## 2. ChromaDB (Mevcut)
Chroma açık kaynaklı bir vektör veritabanıdır ve özel olarak AI uygulama geliştirmeyi hızlandırmak için yapılmıştır.

- **Avantajları:** Tamamen yerel (local) çalışabilir. Python'da SQLite gibi dosya dizinine kaydedilerek sıfır kurulumla kullanılabilir. `LangChain` ile native olarak mükemmel entegrasyonu vardır.
- **Dezavantajları:** Distributed (dağıtık) yapıda çok büyük ölçekleri (milyonlarca kayıt) tek başına yönetirken Cloud çözümleri kadar stabil olmayabilir.
- **Önerilen Durum:** Geliştirme (Faz 1-4) için kesinlikle ChromaDB'de kalınmalıdır.

## 3. Qdrant
Qdrant, Rust ile yazılmış yüksek performanslı vektör arama motorudur.

- **Avantajları:** Hem local'de (Docker ile) çalışabilir hem de ücretsiz Cloud cluster sağlar. Filtering (bütçe, marka, vegan durumu filtreleme vb.) konusunda Chroma'dan çok daha gelişmiştir. Gelişmiş Payload filtrelemesi sayesinde (ör: "skoru 0.8'den büyük ve fiyati 500'den küçük ve vegan_mi == true olanları bul") AuraMate için çok avantajlı olabilir.
- **Dezavantajları:** Kurulumu ve öğrenme eğrisi Chroma'ya göre bir tık daha zordur.

## Sonuç ve AuraMate İçin Öneri
1. **Şu Anki Faz:** Yerel geliştirme ortamında **ChromaDB** kullanmaya devam edin.
2. **Production'a Geçiş (RAG Güçlendirildiğinde):** Kullanıcı sadece skora veya cosine similarity'ye göre değil, **fiyat, vegan, çevre dostu** gibi kesin metriklere göre meta-veri (metadata) filtrelemesi yapacaktır. Mükemmel metadata filtreleme özelliğinden dolayı **Qdrant Cloud**'a (ücretsiz tier) geçilmesi en mantıklı senaryodur.
3. Ancak DevOps veya Docker uğraşı istenmiyorsa, LangChain entegrasyonu olan **Pinecone**, sorunsuz çalışacak güçlü bir alternatiftir.
