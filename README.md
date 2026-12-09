# Microsserviços: Gestão Escolar

Sistema de gestão escolar dividido em **3 microsserviços Flask** que conversam entre si por HTTP e sobem juntos com **Docker Compose**.

## Arquitetura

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

## Stack
Python · Flask · Flask-RESTful · Flask-SQLAlchemy · Flask-Migrate (Alembic) · marshmallow · requests · Swagger (Flasgger) · Docker · Docker Compose

## Como rodar
```bash
docker compose up --build
```

- Gerenciamento: `http://localhost:5000/apidocs`
- Reservas: `http://localhost:5001/apidocs`
- Atividades: `http://localhost:5002/apidocs`

## O que aprendi
Separar um sistema em serviços independentes, fazer um serviço validar dados em outro, tratar indisponibilidade entre serviços e orquestrar tudo com Docker Compose numa rede própria.

---
Projeto em grupo (Grupo 11) da disciplina de Desenvolvimento de APIs e Microsserviços, curso de ADS da Impacta: Leonardo Diniz Cirino, Rafael Ferracini e Felipe Oliveira.
