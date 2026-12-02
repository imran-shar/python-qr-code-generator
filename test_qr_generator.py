#!/usr/bin/env python3
"""Unit tests for the Day 7 QR Code Generator.

Run with:

    pip install "qrcode[pil]"
    python -m unittest test_qr_generator -v

Images are written to a temporary directory, so the tests never
leave files behind in the project folder.
"""

import os
import tempfile
import unittest

from PIL import Image

from qr_generator import (
    build_qr,
    default_output_name,
    generate_qr,
    make_wifi_payload,
    qr_image_size,
    validate_data,
)


class TestValidateData(unittest.TestCase):
    def test_plain_text_is_valid(self):
        self.assertTrue(validate_data("https://example.com"))

    def test_empty_string_is_invalid(self):
        self.assertFalse(validate_data(""))
        self.assertFalse(validate_data("   "))

    def test_non_string_is_invalid(self):
        self.assertFalse(validate_data(None))
        self.assertFalse(validate_data(123))


class TestBuildQr(unittest.TestCase):
    def test_returns_an_image(self):
        image = build_qr("hello")
        self.assertIsInstance(image, Image.Image)

    def test_image_is_square(self):
        width, height = build_qr("hello").size
        self.assertEqual(width, height)

    def test_bigger_box_size_means_bigger_image(self):
        small = build_qr("hello", box_size=5).size[0]
        big = build_qr("hello", box_size=20).size[0]
        self.assertGreater(big, small)

    def test_higher_error_correction_changes_the_image(self):
        low = build_qr("hello", error_correction="L")
        high = build_qr("hello", error_correction="H")
        self.assertNotEqual(
            list(low.getdata()), list(high.getdata())
        )

    def test_different_text_gives_different_image(self):
        first = build_qr("hello")
        second = build_qr("goodbye")
        self.assertNotEqual(
            list(first.getdata()), list(second.getdata())
        )

    def test_same_text_gives_same_image(self):
        first = build_qr("hello")
        second = build_qr("hello")
        self.assertEqual(list(first.getdata()), list(second.getdata()))

    def test_empty_data_raises(self):
        with self.assertRaises(ValueError):
            build_qr("")
        with self.assertRaises(ValueError):
            build_qr("   ")

    def test_bad_error_level_raises(self):
        with self.assertRaises(ValueError):
            build_qr("hello", error_correction="Z")

    def test_error_level_is_case_insensitive(self):
        image = build_qr("hello", error_correction="h")
        self.assertIsInstance(image, Image.Image)

    def test_bad_box_size_raises(self):
        with self.assertRaises(ValueError):
            build_qr("hello", box_size=0)
        with self.assertRaises(ValueError):
            build_qr("hello", box_size=-3)

    def test_negative_border_raises(self):
        with self.assertRaises(ValueError):
            build_qr("hello", border=-1)

    def test_zero_border_is_allowed(self):
        image = build_qr("hello", border=0)
        self.assertIsInstance(image, Image.Image)


class TestWifiPayload(unittest.TestCase):
    def test_wpa_payload(self):
        self.assertEqual(
            make_wifi_payload("MyHome", "secret123"),
            "WIFI:T:WPA;S:MyHome;P:secret123;;",
        )

    def test_open_network_has_no_password(self):
        self.assertEqual(
            make_wifi_payload("CafeWifi"),
            "WIFI:T:nopass;S:CafeWifi;;",
        )

    def test_hidden_network_flag(self):
        payload = make_wifi_payload("HiddenNet", "pw", hidden=True)
        self.assertIn("H:true;", payload)

    def test_wep_auth(self):
        payload = make_wifi_payload("OldRouter", "abc12", auth="WEP")
        self.assertTrue(payload.startswith("WIFI:T:WEP;"))

    def test_empty_ssid_raises(self):
        with self.assertRaises(ValueError):
            make_wifi_payload("")

    def test_bad_auth_raises(self):
        with self.assertRaises(ValueError):
            make_wifi_payload("MyHome", "pw", auth="WPA3")


class TestGenerateQr(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = os.path.join(self.tmp.name, "test.png")

    def tearDown(self):
        self.tmp.cleanup()

    def test_saves_a_real_png_file(self):
        path = generate_qr("https://example.com", self.out)
        self.assertTrue(os.path.exists(path))
        with Image.open(path) as image:
            self.assertEqual(image.format, "PNG")
            self.assertEqual(image.size[0], image.size[1])

    def test_returns_the_path_written(self):
        self.assertEqual(generate_qr("hello", self.out), self.out)

    def test_adds_png_extension_when_missing(self):
        no_ext = os.path.join(self.tmp.name, "noext")
        path = generate_qr("hello", no_ext)
        self.assertTrue(path.endswith(".png"))
        self.assertTrue(os.path.exists(path))

    def test_default_name_is_derived_from_text(self):
        cwd = os.getcwd()
        os.chdir(self.tmp.name)
        try:
            path = generate_qr("Hello World")
            self.assertTrue(os.path.exists(path))
            self.assertTrue(path.startswith("qr_hello_world"))
        finally:
            os.chdir(cwd)

    def test_empty_data_raises_and_writes_nothing(self):
        with self.assertRaises(ValueError):
            generate_qr("", self.out)
        self.assertFalse(os.path.exists(self.out))


class TestHelpers(unittest.TestCase):
    def test_default_output_name(self):
        self.assertEqual(
            default_output_name("Hello World!"), "qr_hello_world.png"
        )

    def test_default_output_name_for_url(self):
        name = default_output_name("https://example.com/page")
        self.assertTrue(name.startswith("qr_"))
        self.assertTrue(name.endswith(".png"))

    def test_qr_image_size_matches_build(self):
        size = qr_image_size("hello", box_size=10)
        self.assertEqual(size, build_qr("hello", box_size=10).size)


if __name__ == "__main__":
    unittest.main()
