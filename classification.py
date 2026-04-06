import tensorflow as tf
from PIL import Image, ImageOps
import numpy as np
import os

class WeatherCheck:
    """
    Singleton para carregar o modelo uma única vez.
    """
    _model = None
    _class_names = None

    def __init__(self, model_path="models/keras_model.h5", labels_path="models/labels.txt"):
        if WeatherCheck._model is None:
            # Carregar modelo uma vez
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Modelo não encontrado em {model_path}")
            WeatherCheck._model = tf.keras.models.load_model(model_path, compile=False)
            with open(labels_path, "r") as f:
                WeatherCheck._class_names = [line.strip() for line in f.readlines()]
        self.model = WeatherCheck._model
        self.class_names = WeatherCheck._class_names

    def check_weather(self, image):
        """
        Verifica se a imagem apresenta boas condições climáticas.
        Retorna o nome da classe e a confiança.

        Exemplo de classes: "CLEAR", "CLOUDY", "RAINY", "FOGGY", "UNKNOWN"
        """
        try:
            # Redimensionar para 224x224 (cortando do centro)
            size = (224, 224)
            image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)

            # Converter para array e normalizar
            image_array = np.asarray(image)
            normalized = (image_array.astype(np.float32) / 127.5) - 1
            data = np.expand_dims(normalized, axis=0)

            # Predizer
            prediction = self.model.predict(data, verbose=0)
            index = np.argmax(prediction[0])
            confidence = prediction[0][index]
            class_name = self.class_names[index]
            
            class_name = class_name.split(" ")[1]  # Remove o número da classe se presente
            
            # Retorna o nome da classe e a confiança
            return class_name, confidence
        except Exception as e:
            print(f"Erro no weather check: {e}")
            return "ERROR", 0.0  # Em caso de erro, assume UNKNOWN para priorizar deteccao