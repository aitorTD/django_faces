import os
import sys

import boto3

# Uso: python recognition-test.py ruta/a/la/imagen.jpg
session = boto3.Session(region_name=os.environ.get('AWS_REGION', 'us-west-2'))
rekognition = session.client('rekognition')

with open(sys.argv[1], 'rb') as image_file:
    image = image_file.read()

response = rekognition.detect_faces(Image = {'Bytes': image}, Attributes = ['ALL'])

filtered_faces = filter(lambda face: face["AgeRange"]["Low"] >= 18, response['FaceDetails'])
filtered_faces = list(map(lambda face: face['BoundingBox'], filtered_faces))
for face in filtered_faces:
  print(face)