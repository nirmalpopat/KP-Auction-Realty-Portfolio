"""J-03: AI-powered research and comparison through a multi-turn conversation."""
from auctions.tests.helpers import ApiTestCase, load_catalog


def remember(history, message, reply):
    return history + [
        {'role': 'user', 'text': message},
        {'role': 'assistant', 'text': reply['reply'], 'auctionIds': [str(p['auctionId']) for p in reply['matchedProperties']]},
    ]


class AIResearchJourneyTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        load_catalog()

    def test_j_03_ai_research_and_comparison_conversation(self):
        # J-03-02: typo-tolerant search capped to the requested count.
        msg = 'give me 2 phicical'
        t1 = self.chat(msg)
        ids = [str(p['auctionId']) for p in t1['matchedProperties']]
        self.assertEqual(len(ids), 2)
        self.assertTrue(all('physical' in p['possessionType'].lower() for p in t1['matchedProperties']))
        history = remember([], msg, t1)

        # J-03-03: compare the two cards from the previous turn.
        t2 = self.chat('compare these two', history)
        self.assertIn(f'Side-by-Side Auction Comparison: #{ids[0]} vs. #{ids[1]}', t2['reply'])

        # J-03-04: ordinal follow-up resolves to the first card.
        t3 = self.chat('tell me more about the first one', history)
        self.assertIn(f'Comprehensive Property Dossier: Auction #{ids[0]}', t3['reply'])

        # J-03-05: draft an officer inquiry for the same property.
        t4 = self.chat('draft whatsapp inquiry for the first one', history)
        self.assertIn(f'Automated Bank Officer Inquiry Pack: Auction #{ids[0]}', t4['reply'])
        self.assertIn('https://wa.me/', t4['reply'])

        # J-03-06: legal question.
        self.assertIn('Rule 9(4)', self.chat('Can I get a home loan on a bank auction property?')['reply'])

        # J-03-07: tax calculation crosses the 50L TDS threshold.
        self.assertIn('₹60,000', self.chat('calculate payment and cost for 60 lakh property')['reply'])

        # J-03-08: budget consultation asks clarifying questions instead of dumping cards.
        consult = self.chat('i have 40 lakhs what should i buy')
        self.assertIn('Under ₹40 Lakhs', consult['reply'])
        self.assertEqual(len(consult['matchedProperties']), 0)

        # J-03-09: implicit goal enforces physical, non-industrial properties.
        family = self.chat('i want a flat for my family in a peaceful area with no legal headache')
        self.assertGreater(len(family['matchedProperties']), 0)
        for p in family['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())
            self.assertNotEqual(p['assetCategory'], 'Industrial')

        # J-03-10: out-of-coverage city gets zero cards and an Ahmedabad suggestion.
        vadodara = self.chat('do you have property in vadodara')
        self.assertEqual(len(vadodara['matchedProperties']), 0)
        self.assertIn('Ahmedabad', vadodara['reply'])
