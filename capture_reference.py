import cv2

def load_reference_image(image_path='reference.png'):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load image from {image_path}")
        return

    cv2.imshow('Reference Image', img)
    print("Press any key to close window.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    load_reference_image()
