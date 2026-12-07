import json
import shutil
import tempfile
from io import BytesIO
from unittest import mock

from botocore.exceptions import NoCredentialsError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Images

MEDIA_TEMPORAL = tempfile.mkdtemp()


def imagen_de_prueba(nombre='foto.png', tamano=(120, 80)):
    """Devuelve una imagen PNG en memoria lista para subir."""
    buffer = BytesIO()
    Image.new('RGB', tamano, color=(200, 120, 60)).save(buffer, format='PNG')
    return SimpleUploadedFile(nombre, buffer.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=MEDIA_TEMPORAL)
class ImagenesTests(TestCase):

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_TEMPORAL, ignore_errors=True)
        super().tearDownClass()

    def test_subir_imagen_la_guarda_y_redirige_a_la_galeria(self):
        respuesta = self.client.post(reverse('index'), {'file': imagen_de_prueba()})

        self.assertRedirects(respuesta, reverse('display_pics'))
        self.assertEqual(Images.objects.count(), 1)

    def test_la_galeria_muestra_las_imagenes_subidas(self):
        Images.objects.create(file=imagen_de_prueba())

        respuesta = self.client.get(reverse('display_pics'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.context['context']), 1)

    def test_difuminar_crea_una_copia_sin_tocar_la_original(self):
        imagen = Images.objects.create(file=imagen_de_prueba())
        original = Image.open(imagen.file.path).copy()
        zona = {'x': 10, 'y': 10, 'w': 40, 'h': 30}

        respuesta = self.client.post(
            reverse('blur', args=[imagen.id]),
            data=json.dumps({'coords': [zona]}),
            content_type='application/json',
        )

        self.assertEqual(respuesta.status_code, 200)
        imagen.refresh_from_db()
        self.assertTrue(imagen.bluredfile.name.endswith('-blured.png'))
        self.assertEqual(list(Image.open(imagen.file.path).getdata()), list(original.getdata()))

    def test_sin_credenciales_de_aws_responde_503_en_vez_de_fallar(self):
        imagen = Images.objects.create(file=imagen_de_prueba())
        cliente_falso = mock.Mock()
        cliente_falso.detect_faces.side_effect = NoCredentialsError()

        with mock.patch('images_app.views.boto3.Session') as sesion:
            sesion.return_value.client.return_value = cliente_falso
            respuesta = self.client.get(reverse('aws', args=[imagen.id]))

        self.assertEqual(respuesta.status_code, 503)
        self.assertIn('error', respuesta.json())

    def test_detecta_solo_las_caras_de_menores(self):
        imagen = Images.objects.create(file=imagen_de_prueba())
        caja_menor = {'Width': 0.2, 'Height': 0.3, 'Left': 0.1, 'Top': 0.1}
        caja_adulto = {'Width': 0.2, 'Height': 0.3, 'Left': 0.6, 'Top': 0.1}
        cliente_falso = mock.Mock()
        cliente_falso.detect_faces.return_value = {'FaceDetails': [
            {'AgeRange': {'Low': 8, 'High': 12}, 'BoundingBox': caja_menor},
            {'AgeRange': {'Low': 30, 'High': 38}, 'BoundingBox': caja_adulto},
        ]}

        with mock.patch('images_app.views.boto3.Session') as sesion:
            sesion.return_value.client.return_value = cliente_falso
            respuesta = self.client.get(reverse('aws', args=[imagen.id]))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), [caja_menor])
