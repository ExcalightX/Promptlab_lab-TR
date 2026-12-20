export type UserPublic = {
  kullanici_id: number;
  ad_soyad: string;
  eposta: string;
  dogum_yili: number | null;
  rol: string;
  kvkk_metin_surumu: string;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
};

export type MessageResponse = {
  detail: string;
};

export type RegisterPayload = {
  ad_soyad: string;
  eposta: string;
  sifre: string;
  dogum_yili: number;
  kvkk_onayi: boolean;
  veli_onayi_beyani: boolean;
};

export type LoginPayload = {
  eposta: string;
  sifre: string;
};
