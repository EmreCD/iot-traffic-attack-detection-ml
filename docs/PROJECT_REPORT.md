# IoT Saldiri Tespiti Proje Raporu

## Amac

Bu projenin amaci CTU-IoT-23 veri setindeki ag akis kayitlarini kullanarak IoT
trafigini `Benign` ve `Malicious` olarak siniflandirmaktir. Calismada PCAP
dosyalari yerine Zeek/Bro tarafindan uretilen `conn.log.labeled` dosyalari
kullanilmistir. Bu tercih, veri boyutunu azaltir ve makine ogrenmesi icin
dogrudan kullanilabilir akis ozellikleri saglar.

## Veri Seti

Kullanilan senaryolar:

| Senaryo | Benign | Malicious |
| --- | ---: | ---: |
| CTU-IoT-Malware-Capture-20-1 | 3193 | 16 |
| CTU-IoT-Malware-Capture-21-1 | 3272 | 14 |
| CTU-IoT-Malware-Capture-3-1 | 4536 | 151567 |

Toplamda 162598 baglanti kaydi kullanilmistir. Veri setinde sinif dengesizligi
bulundugu icin modeller `class_weight="balanced"` ayariyla egitilmistir.

## Ozellikler

Kullanilan sayisal ozellikler:

- `duration`, `orig_bytes`, `resp_bytes`
- `orig_pkts`, `resp_pkts`
- `orig_ip_bytes`, `resp_ip_bytes`
- kaynak/hedef portlari
- zaman bilgisinden uretilen saat
- kaynak/hedef IP adresinin private agda olup olmadigi

Kategorik ozellikler:

- `proto`
- `service`
- `conn_state`
- `history`

Kategorik alanlar one-hot encoding ile sayisallastirilmistir.

## Modeller

Iki model karsilastirilmistir:

| Model | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.999975 | 1.000000 | 0.999974 | 0.999987 |
| Random Forest | 0.999975 | 1.000000 | 0.999974 | 0.999987 |

F1 skoruna gore iki model de ayni performansi gostermistir. Script en iyi model
olarak ilk siradaki Logistic Regression modelini raporlamaktadir.

## Sonuc

Secilen uc CTU-IoT-23 senaryosu uzerinde benign ve saldirgan trafik cok yuksek
basariyla ayrilmistir. `conn_state`, paket/byte sayilari, port bilgileri ve
protokol gibi akis ozellikleri siniflandirma icin yeterli sinyal saglamistir.

## Sinirliliklar ve Gelistirme

Bu surumde veri egitim ve test icin rastgele bolunmustur. Daha guclu bir
akademik degerlendirme icin bir sonraki adimda senaryo bazli test yapilabilir:
ornegin iki senaryoda egitip baska bir senaryoda test etmek. Ayrica arsivdeki
daha buyuk `conn.log.labeled` dosyalari da eklenerek veri cesitliligi
artirilabilir.

## Calistirma

```powershell
venv\Scripts\python.exe main.py
```

Uretilen dosyalar:

- `report/model_metrics.csv`
- `report/dataset_summary.csv`
- `report/*_classification_report.txt`
- `outputs/label_distribution.png`
- `outputs/*_confusion_matrix.png`
