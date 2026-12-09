# 🎓 Microsserviços: Gestão Escolar

[![CI](https://github.com/rafaelferracinidev/microservicos-projeto/actions/workflows/ci.yml/badge.svg)](https://github.com/rafaelferracinidev/microservicos-projeto/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST-000000?logo=flask)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

Sistema de gestão escolar dividido em **3 microsserviços Flask** que conversam entre si por HTTP e sobem juntos com **Docker Compose**.

## 🏗️ Arquitetura

| Serviço | Porta | Responsabilidade |
|---|---|---|
| **gerenciamento** | 5000 | Cadastro de professores, turmas e alunos (CRUD), com migrações de banco |
| **reservas** | 5001 | Reservas, validando os IDs no serviço de gerenciamento |
| **atividades** | 5002 | Atividades e notas, validando professor e turma no serviço de gerenciamento |

```
reservas ──┐
           ├──HTTP──> gerenciamento (fonte dos cadastros)
atividades ┘
```

Cada serviço tem seu próprio banco SQLite. Antes de gravar, **reservas** e **atividades** consultam o **gerenciamento** para confirmar que o professor ou a turma existem. Se ele estiver fora do ar, a resposta é 503; se o ID não existir, 404.

## 🧱 Stack
Python · Flask · Flask-RESTful · Flask-SQLAlchemy · Flask-Migrate (Alembic) · marshmallow · requests · Swagger (Flasgger) · pytest · Docker · Docker Compose · GitHub Actions

## 🚀 Como rodar
```bash
git clone https://github.com/rafaelferracinidev/microservicos-projeto.git
cd microservicos-projeto
docker compose up --build
```

- Gerenciamento: `http://localhost:5000/apidocs`
- Reservas: `http://localhost:5001/apidocs`
- Atividades: `http://localhost:5002/apidocs`

## 🧪 Testes
Cada serviço tem testes com **pytest**. Nos serviços de reservas e atividades, a chamada HTTP ao gerenciamento é simulada (mock) para testar os três cenários: ID existe (201), ID não existe (404) e gerenciamento fora do ar (503). O GitHub Actions roda os testes dos 3 serviços em paralelo e depois valida o build das imagens Docker.

```bash
cd reservas            # ou gerenciamento / atividades
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
```

## 🧠 O que aprendi
Separar um sistema em serviços independentes, fazer um serviço validar dados em outro, tratar indisponibilidade entre serviços e orquestrar tudo com Docker Compose numa rede própria.

---
Projeto em grupo (Grupo 11) da disciplina de Desenvolvimento de APIs e Microsserviços, curso de ADS da Impacta: Leonardo Diniz Cirino, Rafael Ferracini e Felipe Oliveira.
