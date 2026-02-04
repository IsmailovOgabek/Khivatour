#!/usr/bin/env python
"""
Setup script for GetYourGuide Clone Django project.
"""
from setuptools import setup, find_packages

setup(
    name='getyourguide-clone',
    version='1.0.0',
    description='A Django-based travel booking platform',
    author='Your Name',
    author_email='your.email@example.com',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'Django>=5.0,<5.1',
        'Pillow>=10.0.0',
        'psycopg2-binary>=2.9.9',
        'python-slugify>=8.0.0',
        'django-crispy-forms>=2.1',
        'crispy-bootstrap5>=2023.10',
        'django-environ>=0.11.2',
        'gunicorn>=21.2.0',
        'whitenoise>=6.6.0',
    ],
    python_requires='>=3.12',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Environment :: Web Environment',
        'Framework :: Django',
        'Framework :: Django :: 5.0',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.12',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
    ],
)
