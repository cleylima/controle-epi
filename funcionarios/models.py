from django.db import models


class Funcionario(models.Model):

    nome = models.CharField(
        max_length=150
    )

    cpf = models.CharField(
        max_length=14,
        unique=True,
        blank=True,
        null=True,
        verbose_name="CPF"
    )

    email = models.EmailField(
        blank=True,
        null=True
    )

    telefone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    setor = models.CharField(
        max_length=100
    )

    funcao = models.CharField(
        max_length=100
    )

    ativo = models.BooleanField(
        default=True
    )

    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["nome"]

        indexes = [
            models.Index(
                fields=["ativo", "nome"],
                name="func_ativo_nome_idx"
            ),
        ]

    def __str__(self):
        return self.nome