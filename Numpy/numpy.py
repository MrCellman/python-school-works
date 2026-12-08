import matplotlib.pyplot as plt
import numpy as np

img = plt.imread('campus.jpg')
print(f"原图形状: {img.dtype}, {img.shape}")

plt.figure(figsize=(4, 4))
plt.imshow(img)
plt.title("Original Image")
plt.axis('off')
plt.show()

# 图像裁剪
img_crop = img[30:300, 700:1000]

plt.figure(figsize=(4, 4))
plt.imshow(img_crop)
plt.title("Cropped Image")
plt.axis('off')
plt.show()

# 整体调暗60%
dark = (img_crop * 0.4).astype(np.uint8)  # 调暗60%即乘以0.4

plt.figure(figsize=(4, 4))
plt.imshow(dark)
plt.title("Darkened Image (40% brightness)")
plt.axis('off')
plt.show()

# 灰度处理
gray = img_crop.dot([0.299, 0.587, 0.114])
gray_uint8 = np.clip(gray, 0, 255).astype(np.uint8) if gray.max() > 1 else gray

plt.figure(figsize=(4, 4))
plt.imshow(gray_uint8, cmap='gray')
plt.title("Grayscale Image")
plt.axis('off')
plt.show()


# 马赛克效果
def mosaic(img_arr, block_size=10):
    """对图像进行马赛克处理"""
    h, w = img_arr.shape[:2]

    small = img_arr[::block_size, ::block_size]

    mosaic_img = np.repeat(np.repeat(small, block_size, axis=0), block_size, axis=1)

    return mosaic_img[:h, :w]


mosaic_img = mosaic(img_crop, block_size=15)

plt.figure(figsize=(4, 4))
plt.imshow(mosaic_img)
plt.title("Mosaic Image")
plt.axis('off')
plt.show()
