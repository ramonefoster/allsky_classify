"""
Script para classificar imagens allsky usando o modelo de classificação de clima.

"""
import shutil
import os
from pathlib import Path
from PIL import Image
import argparse
from classification import WeatherCheck

def check_image(image_path):
    with Image.open(image_path) as img:
        weather_checker = WeatherCheck()
        return weather_checker.check_weather(img)

def move_image(image_path, dest_folder):
    """Move a imagem para uma pasta destino"""
    image_parent = Path(image_path).parent
    dest_folder = image_parent / dest_folder
    dest_folder.mkdir(exist_ok=True)
    shutil.move(image_path, dest_folder)

def main():
    p = argparse.ArgumentParser(description="Detecta satélites e meteoros em imagens astronômicas.")
    p.add_argument("--input", required=True, type=str, help="Arquivo de imagem (FITS, PNG, JPG, BMP, TIFF) ou pasta contendo imagens.")
    p.add_argument("--good-image", default="good_image", type=str, help="Pasta para mover imagens com boa qualidade.")
    p.add_argument("--bad-image", default="bad_image", type=str, help="Pasta para mover imagens com má qualidade.")
    p.add_argument("--bad-only", action="store_true", help="mover apenas imagens ruins")

    args = p.parse_args()

    input_path = args.input
    result = ["UNKNOWN", 0.0]  # Valor padrão caso não haja imagens processadas

    # verificar se é arquivo ou pasta
    if Path(input_path).is_file():
        result = check_image(input_path)

        if result[0] == "SATURATED":
            move_image(img_file, args.bad_image)
            print(f"{img_file.name}: {result[0]} ({result[1]:.2f}) -> Moved to {args.bad_image}")
        else:    
            if not args.bad_only:    
                move_image(img_file, args.good_image)
                print(f"{img_file.name}: {result[0]} ({result[1]:.2f}) -> Moved to {args.good_image}")

    elif Path(input_path).is_dir():
        for img_file in Path(input_path).glob("*.*"):
            if img_file.suffix.lower() in [".fits", ".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
                result = check_image(img_file)
                
            if result[0] == "SATURATED":
                # move_image(img_file, args.bad_image)
                print(f"{img_file.name}: {result[0]} ({result[1]:.2f}) -> Moved to {args.bad_image}")
            else:     
                if not args.bad_only:   
                    # move_image(img_file, args.good_image)
                    print(f"{img_file.name}: {result[0]} ({result[1]:.2f}) -> Moved to {args.good_image}")

if __name__ == "__main__":
    main()
