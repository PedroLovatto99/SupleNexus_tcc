from .scrapers.metabuscador import *
from celery import shared_task

@shared_task
def rodar_processo_max():
    processo_sites('maxtitanium')

@shared_task
def rodar_processo_growth():
    processo_sites('growth')

@shared_task
def rodar_processo_darklab():
    processo_sites('darklab')

@shared_task
def rodar_processo_integralmedica():
    processo_sites('integralmedica')

@shared_task
def rodar_processo_dux():
    processo_sites('dux')

@shared_task
def rodar_processo_soldiers():
    processo_sites('soldiers')

@shared_task
def rodar_processo_blackskull():
    processo_sites('blackskull')

# @shared_task
# def rodar_processo_nutrify():
#     processo_sites('nutrify')
