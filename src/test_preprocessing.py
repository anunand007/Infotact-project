from pathlib import Path
import unittest

import pandas as pd


class TestPreprocessing(unittest.TestCase):

	@classmethod
	def setUpClass(cls):
		project_folder = Path(__file__).resolve().parent.parent

		cls.file_path = (
			project_folder
			/ "data"
			/ "processed"
			/ "focus_cleaned_intermediate.csv"
		)

		cls.df = pd.read_csv(cls.file_path)

	def test_dataset_dimensions(self):
		self.assertEqual(self.df.shape, (10000, 49))

	def test_duplicate_records(self):
		self.assertEqual(self.df.duplicated().sum(), 0)

	def test_billed_cost_completeness(self):
		self.assertEqual(self.df["BilledCost"].isna().sum(), 0)

	def test_effective_cost_completeness(self):
		self.assertEqual(self.df["EffectiveCost"].isna().sum(), 0)

	def test_billing_currency(self):
		self.assertTrue(self.df["BillingCurrency"].eq("USD").all())

	def test_missing_indicators(self):
		columns = [
			"ConsumedQuantity",
			"ContractedCost",
			"ContractedUnitPrice",
			"ListCost",
			"ListUnitPrice",
			"PricingQuantity",
		]

		for column in columns:
			with self.subTest(column=column):
				expected = self.df[column].isna().astype(int)
				actual = self.df[f"{column}_was_missing"]

				self.assertTrue(actual.eq(expected).all())


if __name__ == "__main__":
	unittest.main(verbosity=2)
