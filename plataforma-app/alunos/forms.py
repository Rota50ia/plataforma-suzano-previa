from django import forms
from . import email_ficticio
from .models import PedidoFicticio


class ConferenciaFicticiaForm(forms.ModelForm):
    class Meta:
        model = PedidoFicticio
        fields = ['relacao', 'identidade', 'vinculo', 'direito', 'email', 'revisao_humana']
        labels = {
            'relacao': 'Relação entre comprador e aluno',
            'identidade': 'Identidade conferida na simulação',
            'vinculo': 'Vínculo com o aluno conferido na simulação',
            'direito': 'Direito ao curso conferido na simulação',
            'email': 'Confirmação simulada de e-mail',
            'revisao_humana': 'Revisão humana simulada concluída',
        }

    def clean(self):
        dados = super().clean()
        if dados.get('email') == 'confirmado_simulado' and not email_ficticio.confirmado(self.instance):
            raise forms.ValidationError('Confirme primeiro o código na caixa fictícia deste pedido.')
        if self.data.get('acao') == 'liberar':
            if not all(dados.get(campo) for campo in ('identidade', 'vinculo', 'direito', 'revisao_humana')):
                raise forms.ValidationError('Conclua as quatro conferências simuladas antes de liberar.')
            if dados.get('relacao') not in ('mesma_pessoa', 'pessoas_diferentes'):
                raise forms.ValidationError('Informe a relação entre comprador e aluno.')
            if dados.get('email') not in ('confirmado_simulado', 'revisao_whatsapp'):
                raise forms.ValidationError('Informe a confirmação simulada do e-mail ou a exceção por WhatsApp.')
        return dados
