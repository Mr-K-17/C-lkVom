from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import TreatmentGuide
from .serializers import TreatmentGuideSerializer


class TreatmentListView(generics.ListAPIView):
    permission_classes = (AllowAny,)
    serializer_class = TreatmentGuideSerializer
    queryset = TreatmentGuide.objects.all()


class TreatmentDetailView(generics.RetrieveAPIView):
    permission_classes = (AllowAny,)
    serializer_class = TreatmentGuideSerializer
    queryset = TreatmentGuide.objects.all()


class TreatmentByDiseaseView(APIView):
    permission_classes = (AllowAny,)

    def get(self, request, disease_name):
        try:
            guide = TreatmentGuide.objects.get(
                disease_name__iexact=disease_name
            )
            serializer = TreatmentGuideSerializer(guide)
            return Response(serializer.data)
        except TreatmentGuide.DoesNotExist:
            return Response(
                {'error': f'No treatment found for {disease_name}'},
                status=status.HTTP_404_NOT_FOUND
            )


class AddTreatmentDataView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        # Seed default treatment data
        treatments = [
    # ── Viral Diseases ──────────────────────────────────────
    {
        'disease_name': 'grasserie',
        'cause': 'Nuclear Polyhedrosis Virus (NPV) — Bombyx mori NPV (BmNPV)',
        'symptoms': 'Larvae become swollen and shiny. Fragile skin that ruptures easily. Milky/yellowish body fluid leaks after death. Intersegmental swelling. Cannot spin cocoon.',
        'treatment': '1. IMMEDIATELY remove and destroy all infected larvae by burning or deep burial. 2. Disinfect rearing trays with 2% formalin solution. 3. Avoid feeding wet mulberry leaves. 4. No cure available — prevention is the only solution. 5. Consult nearest sericulture officer immediately.',
        'prevention': '1. Use disease-free certified eggs (DFLs) only. 2. Disinfect rearing house with 2% formalin before each batch. 3. Maintain proper ventilation and avoid overcrowding. 4. Avoid exposure to UV light during rearing. 5. Collect and destroy dead larvae daily.',
        'severity': 'high'
    },
    {
        'disease_name': 'cytoplasmic_polyhedrosis',
        'cause': 'Cytoplasmic Polyhedrosis Virus (CPV)',
        'symptoms': 'White midgut visible through body wall. Poor feeding and slow growth. Diarrhea and loose droppings. Larvae become pale and inactive. High mortality in later instars.',
        'treatment': '1. Remove infected larvae immediately. 2. Disinfect rearing equipment with bleach solution (1%). 3. Improve ventilation in rearing house. 4. Feed fresh dry mulberry leaves only. 5. Reduce larval density in trays.',
        'prevention': '1. Maintain hygienic rearing conditions. 2. Avoid feeding damaged or wet leaves. 3. Disinfect rearing house before each batch. 4. Use certified disease-free eggs. 5. Regularly clean rearing trays with disinfectant.',
        'severity': 'medium'
    },
    {
        'disease_name': 'infectious_flacherie',
        'cause': 'Infectious Flacherie Virus (IFV) often combined with bacteria like Streptococcus',
        'symptoms': 'Loss of appetite and vomiting. Diarrhea with foul-smelling droppings. Body becomes soft and dark/black. Larvae stop moving and die quickly. Dead larvae turn black and emit bad odor.',
        'treatment': '1. Isolate affected larvae immediately. 2. Disinfect rearing equipment with 0.5% bleach. 3. Remove and destroy dead larvae daily. 4. Apply lime powder on rearing bed. 5. Improve ventilation and reduce humidity.',
        'prevention': '1. Feed only fresh dry mulberry leaves. 2. Avoid overfeeding. 3. Maintain optimal temperature (24-28°C) and humidity (70-80%). 4. Disinfect rearing house before each batch. 5. Practice good personal hygiene while handling larvae.',
        'severity': 'high'
    },
    {
        'disease_name': 'densonucleosis',
        'cause': 'Densovirus (DNV) — affects young larvae primarily',
        'symptoms': 'Slow growth and reduced feeding. Larvae become sluggish and pale. High mortality especially in 1st and 2nd instar larvae. Irregular molting. Reduced cocoon production.',
        'treatment': '1. Remove and destroy infected larvae. 2. Disinfect rearing trays with formalin. 3. Maintain strict hygiene in rearing house. 4. Reduce stress on larvae by maintaining optimal conditions.',
        'prevention': '1. Use certified disease-free eggs. 2. Maintain strict sanitation. 3. Avoid mixing larvae of different ages. 4. Disinfect all equipment between batches.',
        'severity': 'medium'
    },

    # ── Bacterial Diseases ───────────────────────────────────
    {
        'disease_name': 'bacterial_flacherie',
        'cause': 'Bacteria — Serratia marcescens, Streptococcus faecalis, Staphylococcus aureus',
        'symptoms': 'Larvae become weak and stop feeding. Diarrhea with foul-smelling droppings. Body becomes soft and discolored. Dead larvae emit extremely foul smell. Gut contents become liquid.',
        'treatment': '1. Apply 0.3% bleaching powder on rearing bed. 2. Remove and destroy infected larvae immediately. 3. Disinfect rearing house with 2% formalin. 4. Improve ventilation. 5. Feed dry mulberry leaves only. 6. Add vitamin supplements to mulberry leaves.',
        'prevention': '1. Maintain strict hygiene — wash hands before handling larvae. 2. Disinfect rearing house before each batch. 3. Feed fresh dry leaves only. 4. Avoid overcrowding. 5. Maintain optimal temperature and humidity. 6. Remove dead larvae and droppings daily.',
        'severity': 'high'
    },
    {
        'disease_name': 'septicemia',
        'cause': 'Bacillus thuringiensis, Pseudomonas aeruginosa and other opportunistic bacteria',
        'symptoms': 'Black spots appearing on larval body. Sudden body discoloration (black/dark brown). Sudden unexpected death. Body becomes limp and dark. Hemolymph becomes dark and cloudy.',
        'treatment': '1. IMMEDIATELY isolate and destroy all infected larvae by burning. 2. Disinfect entire rearing area with 5% bleach. 3. Apply lime powder generously on rearing bed. 4. Check for wounds or injuries on larvae that may have caused infection. 5. Consult sericulture officer immediately.',
        'prevention': '1. Prevent physical injury to larvae during handling. 2. Maintain strict sanitation. 3. Control insect pests that may wound larvae. 4. Disinfect all tools and equipment. 5. Maintain proper temperature — avoid heat stress.',
        'severity': 'high'
    },

    # ── Fungal Diseases ──────────────────────────────────────
    {
        'disease_name': 'white_muscardine',
        'cause': 'Beauveria bassiana — white entomopathogenic fungus',
        'symptoms': 'Body becomes stiff and hard after death (mummification). White cottony fungal growth covers entire body. Larvae stop feeding and moving before death. Body turns chalky white. Can spread rapidly in humid conditions.',
        'treatment': '1. Apply lime powder liberally on rearing bed and surroundings. 2. Maintain dry conditions — reduce humidity below 75%. 3. Remove infected larvae immediately using gloves. 4. Spray antifungal solution (thiram 0.1%) on rearing equipment. 5. Increase ventilation and air circulation.',
        'prevention': '1. Maintain low humidity in rearing house (70-75%). 2. Avoid overcrowding of larvae. 3. Apply lime powder regularly on floor. 4. Disinfect rearing house with antifungal agents. 5. Ensure good ventilation. 6. Avoid wet/damp rearing conditions.',
        'severity': 'medium'
    },
    {
        'disease_name': 'green_muscardine',
        'cause': 'Metarhizium anisopliae — green entomopathogenic fungus',
        'symptoms': 'Green fungal growth on dead larvae. Body becomes hard and mummified. Greenish powder (fungal spores) visible on larvae. Rapid spread in humid conditions.',
        'treatment': '1. Remove infected larvae immediately with gloves. 2. Apply lime powder on rearing bed. 3. Reduce humidity in rearing house. 4. Spray antifungal solution on rearing equipment. 5. Burn or bury infected larvae far from rearing area.',
        'prevention': '1. Maintain low humidity. 2. Good ventilation. 3. Regular disinfection with antifungal agents. 4. Avoid moisture accumulation in rearing house.',
        'severity': 'medium'
    },
    {
        'disease_name': 'aspergillosis',
        'cause': 'Aspergillus flavus, Aspergillus niger — opportunistic mold fungi',
        'symptoms': 'Black or green mold growth on larvae or pupae. Larvae become lethargic and stop feeding. Affected pupae show mold growth inside cocoon. Moldy smell in rearing house.',
        'treatment': '1. Remove moldy larvae and pupae immediately. 2. Apply lime powder in rearing area. 3. Reduce moisture — improve drainage and ventilation. 4. Spray copper oxychloride 0.1% on rearing trays. 5. Discard infected cocoons.',
        'prevention': '1. Store mulberry leaves in dry conditions. 2. Maintain proper drainage in rearing house. 3. Avoid overfeeding that leaves decaying leaf material. 4. Regular cleaning of rearing trays. 5. Control humidity strictly.',
        'severity': 'medium'
    },

    # ── Protozoan Disease ─────────────────────────────────────
    {
        'disease_name': 'pebrine',
        'cause': 'Nosema bombycis — microsporidian protozoan parasite',
        'symptoms': 'Black pepper-like spots on larval body. Irregular and stunted growth. Poor cocoon quality and incomplete spinning. Eggs from infected moths also carry the disease (vertical transmission). High mortality across all stages.',
        'treatment': '1. DESTROY ALL affected batches IMMEDIATELY — this disease is incurable and highly contagious. 2. Burn all infected larvae, pupae, moths, and eggs. 3. Thoroughly disinfect entire rearing house with 2% formalin. 4. Disinfect all equipment, trays, and tools. 5. Do NOT use eggs from infected moths next season. 6. Report to sericulture department immediately.',
        'prevention': '1. Use ONLY certified disease-free eggs (DFLs) from approved sources. 2. Microscopically examine parent moths before using their eggs. 3. Strict quarantine — do not allow visitors in rearing house. 4. Disinfect rearing house completely before each batch. 5. Never mix eggs from unknown sources. 6. Regular inspection of larvae for spots.',
        'severity': 'high'
    },

    # ── Healthy ──────────────────────────────────────────────
    {
        'disease_name': 'healthy',
        'cause': 'No disease detected',
        'symptoms': 'Normal body color and texture. Active movement and good appetite. Regular feeding on mulberry leaves. Normal growth and molting. Good cocoon spinning.',
        'treatment': 'Continue regular care. Maintain temperature 24-28°C and humidity 70-85%. Feed fresh mulberry leaves 3-4 times daily. Keep rearing trays clean. Monitor larvae daily for any signs of disease.',
        'prevention': '1. Regular cleaning of rearing trays. 2. Proper ventilation. 3. Fresh mulberry leaves only. 4. Maintain optimal temperature and humidity. 5. Weekly disinfection of rearing area.',
        'severity': 'low'
    },
]

        created_count = 0
        for t in treatments:
            obj, created = TreatmentGuide.objects.get_or_create(
                disease_name=t['disease_name'],
                defaults=t
            )
            if created:
                created_count += 1

        return Response({
            'message': f'{created_count} treatment guides added!',
            'total_guides': TreatmentGuide.objects.count()
        })