from ultralytics import YOLO
import cv2
import matplotlib.pyplot as plt
import os

# =====================================
# НАСТРОЙКИ
# =====================================
MODEL_PATH = '../notebooks/runs/results/wheat_grain/weights/best.pt'
IMAGE_PATH = '../data/datasets/wheat-quality-detection/test/images/0000069_jpg.rf.7d759d801304e53db9a2e38d1d43ddc0.jpg'
CONF = 0.2
BAD_THRESHOLD = 30  # если % брака > 30% → партия отклонена

# =====================================
# АНАЛИЗ
# =====================================
model = YOLO(MODEL_PATH)

results = model.predict(
    source=IMAGE_PATH,
    conf=CONF,
    iou=0.5,
    verbose=False
)

r = results[0]

# Считаем классы
counts = {'bad seed': 0, 'healthy seed': 0, 'impurity': 0}
for cls in r.boxes.cls.tolist():
    name = r.names[int(cls)]
    counts[name] += 1

total = sum(counts.values())

# =====================================
# ОТЧЁТ
# =====================================
print("=" * 45)
print("   АНАЛИЗ КАЧЕСТВА ЗЕРНА ПШЕНИЦЫ")
print("=" * 45)

if total == 0:
    print("❌ Зёрна не обнаружены!")
else:
    print(f"\nВсего зёрен найдено: {total}\n")
    for name, count in counts.items():
        pct = count / total * 100
        bar = "█" * int(pct / 5)
        print(f"  {name:15} {count:4} шт  ({pct:5.1f}%)  {bar}")

    bad_pct = counts['bad seed'] / total * 100
    imp_pct = counts['impurity'] / total * 100
    total_bad = bad_pct + imp_pct

    print(f"\n{'=' * 45}")
    print(f"  Общий % брака: {total_bad:.1f}%")
    print(f"  Порог:         {BAD_THRESHOLD}%")

    if total_bad > BAD_THRESHOLD:
        print(f"\n  ❌ ПАРТИЯ ОТКЛОНЕНА")
        print(f"     Брак превышает допустимый порог!")
    else:
        print(f"\n  ✅ ПАРТИЯ ПРИНЯТА")
        print(f"     Качество соответствует стандарту")

    print("=" * 45)

# =====================================
# ВИЗУАЛИЗАЦИЯ
# =====================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Картинка с рамками
img = r.plot()
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
ax1.imshow(img_rgb)
ax1.set_title('Детекция зёрен', fontsize=14)
ax1.axis('off')

# Круговая диаграмма
if total > 0:
    labels = [f"{k}\n{v} шт" for k, v in counts.items() if v > 0]
    values = [v for v in counts.values() if v > 0]
    colors = ['#e74c3c', '#2ecc71', '#f39c12'][:len(values)]

    ax2.pie(values, labels=labels, colors=colors,
            autopct='%1.1f%%', startangle=90,
            textprops={'fontsize': 11})
    ax2.set_title('Распределение классов', fontsize=14)

plt.tight_layout()

# Сохраняем
os.makedirs('../results/images', exist_ok=True)
plt.savefig('../results/images/analysis_result.png',
            dpi=150, bbox_inches='tight')
plt.show()
print("\nВизуализация сохранена: results/images/analysis_result.png")