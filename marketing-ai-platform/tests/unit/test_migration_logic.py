import unittest
from src.services.migration_service import MigrationService

class TestMigrationLogic(unittest.TestCase):
    def test_dependency_resolution(self):
        service = MigrationService()
        
        # Mock Registry: Pretend "Brands" is already created
        service.table_registry = {"Brands": "tbl1234567890"}
        
        # Input Field requiring Link
        input_fields = [
            {
                "name": "Campaign Name", 
                "type": "singleLineText"
            },
            {
                "name": "Brand Link", 
                "type": "multipleRecordLinks", 
                "options": {"linkedTableId": "Brands"} # This should be replaced
            }
        ]
        
        # Run Resolver
        output_fields = service._resolve_dependencies(input_fields)
        
        # Assertions
        self.assertEqual(output_fields[0]['name'], "Campaign Name")
        self.assertEqual(output_fields[1]['options']['linkedTableId'], "tbl1234567890")
        print("\n✅ Dependency Resolution Test Passed")

if __name__ == '__main__':
    unittest.main()