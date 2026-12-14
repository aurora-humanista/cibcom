"""Incidência das compras por marca. Cada firma recebe o preço que cobrou."""

import numpy as np

from reserva.ensaio import enable_market_modules
from .perfis import Accounts, divide

enable_market_modules()
from lojas import Sellers, paid_orders  # noqa: E402


class Brands(Accounts, Sellers):
    def __init__(self, w, p, households):
        super().__init__(w, p, False)
        self.setup(w, households)

    def checkout(self, t, level, budget, available, procurement):
        if abs(budget - self.vouchers) > 1.0e-7:
            raise ArithmeticError("Dotação diária não prevista.")
        basic = procurement.sum(0)
        offers = available.sum(0)
        budgets, wants, total = self.requests(t, level, basic, offers, self.post)
        initial, extra = paid_orders(total, self.prices, self.weight, self.post, available, self.groups)
        # Todas as famílias encontram as mesmas marcas de cada produto.
        # A proporção de seus pedidos acompanha as tentativas em outros fornecedores.
        weights = divide(wants, total)
        paid = weights * initial.sum(0)
        units = weights * (initial / self.prices).sum(0)
        # A parte não atendida da primeira compra paga alternativas da categoria.
        if np.any(extra):
            missing = np.maximum(0.0, wants * self.post - paid)
            for group in self.groups:
                balance = missing[:, group].sum(1)
                fraction = divide(balance, balance.sum())[:, None]
                paid[:, group] += fraction * extra[:, group].sum(0)
                units[:, group] += fraction * (extra[:, group] / self.prices[:, group]).sum(0)
        self.bought[t] = units
        self.paid[t] = paid.sum(1)
        self.max_error = max(
            self.max_error,
            abs(paid.sum(0) - initial.sum(0) - extra.sum(0)).max(),
            abs(units.sum(0) - ((initial + extra) / self.prices).sum(0)).max(),
            abs(wants @ self.post - budgets).max(),
            (self.paid[t] - budgets).max(),
            -units.min(),
        )
        if self.max_error > 1.0e-7:
            raise ArithmeticError("Os pagamentos das famílias não reproduzem as vendas das marcas.")
        return total, initial, extra
