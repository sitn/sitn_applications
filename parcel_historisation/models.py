from django.db import models
from django.db.models import Case, CharField, IntegerField, Value, When
from django.db.models.functions import Cast, Length, Right, StrIndex, Substr
from django.contrib.postgres.fields import ArrayField

# Public domains that can be used as parcels in a balance.
PUBLIC_DOMAINS = [
    "DP",
    "DPcom",
    "DPcant",
    "DomCJ",
    "DomTRN",
    "DomBLS",
    "DomTN",
    "DomCFF",
    "DomBN",
    "DomRVT",
]

class State(models.Model):
    name = models.CharField(max_length=1000)

    class Meta:
        db_table = 'parcel_historisation\".\"state'

class Designation(models.Model):
    name = models.CharField(max_length=1000)
    class Meta:
        db_table = 'parcel_historisation\".\"designation'
    @property
    def filename(self):
        return self.name.split('/')[-1]


class Plan(models.Model):
    name = models.CharField(max_length=1000)
    link = models.CharField(max_length=1000)
    plan_number = models.BigIntegerField()
    index = models.IntegerField()
    scale = models.IntegerField(null=True)
    date_plan = models.DateField(null=True)
    cadastre = models.IntegerField()
    id_plan_old = models.BigIntegerField()
    designation = models.ForeignKey(Designation, on_delete=models.SET_NULL, verbose_name='designation', null=True)
    state = models.ForeignKey(State, on_delete=models.SET_NULL, verbose_name='state', null=True)

    class Meta:
        db_table = 'parcel_historisation\".\"plan'

class Operation(models.Model):
    date = models.DateField(null=True)
    user = models.CharField(max_length=200, null=True)
    complement = models.CharField(max_length=5000, null=True)
    old_system = models.BooleanField(default=False)
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, verbose_name='plan', blank=True, null=True)
    infolica_no = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        db_table = 'parcel_historisation\".\"operation'

# OtherOperation types which can reference base parcels (bfs_list, optional):
# 1 = Cadastration, nature, etc. ; 2 = Servitude ; 3 = art. 35 ; 4 = Autre ; 5 = PPE
BASE_BF_OPERATION_TYPES = (1, 2, 3, 4, 5)

class OtherOperation(models.Model):
    type = models.IntegerField()
    operation = models.ForeignKey(Operation, on_delete=models.SET_NULL, verbose_name='operation', related_name="operations", null=True)
    bfs_list = ArrayField(models.CharField(max_length=200, null=True), null=True)

    class Meta:
        db_table = 'parcel_historisation\".\"other_operation'

class DivisonReunion(models.Model):
    operation = models.ForeignKey(Operation, on_delete=models.SET_NULL, verbose_name='operation', null=True)

    class Meta:
        db_table = 'parcel_historisation\".\"division_operation'

class Balance(models.Model):
    source = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    source_rp = models.BooleanField(null=True)
    destination_rp = models.BooleanField(null=True)
    source_origin = models.BooleanField(null=True)
    current_destination = models.BooleanField(null=True)
    division = models.ForeignKey(Operation, on_delete=models.SET_NULL, verbose_name='division', null=True)
    immatriculation_ddp = models.BooleanField(default=False)
    exmatriculation_ddp = models.BooleanField(default=False)

    class Meta:
        db_table = 'parcel_historisation\".\"balance'

class VBalanceSourceNoDest(models.Model):
    source = models.CharField(max_length=200, primary_key=True)
    class Meta:
        db_table = 'parcel_historisation\".\"v_source_no_destination'
        managed = False

    @staticmethod
    def tri_numero_suffixe():
        pos = StrIndex("source", Value("_")) + 1
        finit_par_lettre = {"source__regex": r"[A-Za-z]$"}
        numero = Case(
            When(**finit_par_lettre,
                 then=Cast(Substr("source", pos, Length("source") - pos), IntegerField())),
            default=Cast(Substr("source", pos), IntegerField()),
            output_field=IntegerField(),
        )
        lettre = Case(
            When(**finit_par_lettre, then=Right("source", 1)),
            default=Value(""),
            output_field=CharField(),
        )
        return [numero, lettre]


class VBalanceDestNoSource(models.Model):
    destination = models.CharField(max_length=200, primary_key=True)
    class Meta:
        db_table = 'parcel_historisation\".\"v_destination_no_source'
        managed = False

    @staticmethod
    def tri_numero_suffixe():
        pos = StrIndex("destination", Value("_")) + 1
        finit_par_lettre = {"destination__regex": r"[A-Za-z]$"}
        numero = Case(
            When(**finit_par_lettre,
                    then=Cast(Substr("destination", pos, Length("destination") - pos), IntegerField())),
            default=Cast(Substr("destination", pos), IntegerField()),
            output_field=IntegerField(),
        )
        lettre = Case(
            When(**finit_par_lettre, then=Right("destination", 1)),
            default=Value(""),
            output_field=CharField(),
        )
        return [numero, lettre]


class ParcelsRp(models.Model):
    cadastre = models.IntegerField()
    rp_start_nb = models.IntegerField()
    rp_end_nb = models.IntegerField()
    class Meta:
        db_table = 'parcel_historisation\".\"parcels_rp'


class ParcelsOrigin(models.Model):
    cadastre = models.IntegerField()
    last_bf_nb = models.IntegerField()
    class Meta:
        db_table = 'parcel_historisation\".\"parcels_origin'
