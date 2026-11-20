// Unit tests for the rule-based recommendation (UC007, CR-04) incl. EP/BVA on the 10 km radius (TC006).
const { haversineKm, score, criteria, rankCaregivers, RADIUS_KM, WEIGHTS } = require('../../src/modules/requests/recommendation');

const ORIGIN = { lat: 35.5617, lng: 45.4329 }; // Sulaymaniyah city centre
// 1 degree of latitude is about 111.19 km, so this moves a point north by `km`.
const north = (km) => ({ latitude: ORIGIN.lat + km / 111.195, longitude: ORIGIN.lng });
const cg = (id, km, ratingAvg, experienceYears) => ({ userId: id, ...north(km), ratingAvg, experienceYears });

describe('Haversine distance', () => {
  test('same point is 0 km', () => {
    expect(haversineKm(35.5, 45.4, 35.5, 45.4)).toBe(0);
  });
  test('known distance Sulaymaniyah -> Erbil is about 135 km', () => {
    expect(haversineKm(35.5617, 45.4329, 36.1912, 44.0092)).toBeGreaterThan(140);
    expect(haversineKm(35.5617, 45.4329, 36.1912, 44.0092)).toBeLessThan(150);
  });
  test('1 km north is measured as 1 km', () => {
    const p = north(1);
    expect(haversineKm(ORIGIN.lat, ORIGIN.lng, p.latitude, p.longitude)).toBeCloseTo(1, 2);
  });
});

describe('Weights and criteria', () => {
  test('weights are 30/70, 25/70, 15/70 and add up to 1', () => {
    expect(WEIGHTS.proximity).toBeCloseTo(0.4286, 4);
    expect(WEIGHTS.rating).toBeCloseTo(0.3571, 4);
    expect(WEIGHTS.experience).toBeCloseTo(0.2143, 4);
    expect(WEIGHTS.proximity + WEIGHTS.rating + WEIGHTS.experience).toBeCloseTo(1, 10);
  });
  test('perfect caregiver (0 km, 5 stars, 20+ years) scores 100', () => {
    expect(score({ distanceKm: 0, ratingAvg: 5, experienceYears: 25 })).toBe(100);
  });
  test('worst caregiver inside the radius (10 km, 1 star, 0 years) scores 7', () => {
    expect(score({ distanceKm: 10, ratingAvg: 1, experienceYears: 0 })).toBe(7); // 100 x 25/70 x 0.2
  });
  test('no ratings yet counts as a neutral 3 / 5', () => {
    expect(criteria({ distanceKm: 0, ratingAvg: null, experienceYears: 0 }).rating).toBeCloseTo(0.6);
  });
  test('worked example for the thesis: 2 km, 4.5 stars, 8 years -> 75', () => {
    // 100 x (30/70 x 0.8 + 25/70 x 0.9 + 15/70 x 0.4) = 34.29 + 32.14 + 8.57 = 75.0
    expect(score({ distanceKm: 2, ratingAvg: 4.5, experienceYears: 8 })).toBe(75);
  });
});

describe('Radius filter (BVA on 10 km)', () => {
  test.each([
    [0, true], [9.99, true], [10, true], [10.01, false], [25, false],
  ])('caregiver %p km away included = %p', (km, included) => {
    const ranked = rankCaregivers(ORIGIN, [cg(1, km, 4, 5)]);
    expect(ranked.length === 1).toBe(included);
  });
});

describe('Ranking', () => {
  test('ranks by score and returns at most 5 with rank numbers', () => {
    const list = [cg(1, 9, 3, 1), cg(2, 1, 5, 10), cg(3, 3, 4, 5), cg(4, 5, 4, 15), cg(5, 2, 2, 2), cg(6, 8, 5, 20), cg(7, 0.5, 4.8, 12)];
    const ranked = rankCaregivers(ORIGIN, list);
    expect(ranked).toHaveLength(5);
    expect(ranked.map((r) => r.rank)).toEqual([1, 2, 3, 4, 5]);
    for (let i = 1; i < ranked.length; i += 1) expect(ranked[i - 1].score).toBeGreaterThanOrEqual(ranked[i].score);
    expect(ranked[0].userId).toBe(7); // closest, highly rated, experienced
  });
  test('a tie in score goes to the higher rating, then to the shorter distance', () => {
    const a = { userId: 1, ...north(2), ratingAvg: 4, experienceYears: 0 };
    const b = { userId: 2, ...north(2), ratingAvg: 4, experienceYears: 0 };
    const c = { userId: 3, ...north(1.9), ratingAvg: 4, experienceYears: 0 };
    const ranked = rankCaregivers(ORIGIN, [a, b, c]);
    expect(ranked[0].userId).toBe(3);
  });
  test('no caregivers in range -> empty list (UC007 AF1)', () => {
    expect(rankCaregivers(ORIGIN, [cg(1, 50, 5, 20)])).toEqual([]);
  });
  test('distance is rounded to 2 decimals for display', () => {
    const [r] = rankCaregivers(ORIGIN, [cg(1, 3.14159, 4, 5)]);
    expect(r.distanceKm).toBe(3.14);
  });
});
