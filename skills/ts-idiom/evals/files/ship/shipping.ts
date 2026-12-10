export type Region = "domestic" | "eu" | "world";

export interface Parcel {
  region: Region;
  weightKg: number;
}

export function shippingCents(parcel: Parcel): number {
  const base = baseCents(parcel.region);
  const extra = Math.max(0, Math.ceil(parcel.weightKg) - 1) * 150;
  return base + extra;
}

function baseCents(region: Region): number {
  switch (region) {
    case "domestic":
      return 400;
    case "eu":
      return 900;
    case "world":
      return 1500;
  }
}
