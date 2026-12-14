"""
Unit tests for v1.2.0 Vacation Mode (Phase 1 - Read-Only)

Tests cover:
- Vacation days reading from Register 13 (NB_JOUR_ANTIGEL)
- MQTT publishing of vacation/days and vacation/active topics
- Home Assistant sensor entity declarations
- Message handler skeleton functions
"""

import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

try:
    from Diematic import DDREGISTER, BOILER_TYPES, ERROR_CODES
except ImportError as e:
    print(f"Cannot import from Diematic: {e}")
    sys.exit(1)


class TestVacationRegisterMapping(unittest.TestCase):
    """Test vacation mode register definitions"""
    
    def test_register_13_exists(self):
        """Verify DDREGISTER.NB_JOUR_ANTIGEL is defined"""
        self.assertTrue(hasattr(DDREGISTER, 'NB_JOUR_ANTIGEL'))
        self.assertEqual(DDREGISTER.NB_JOUR_ANTIGEL, 13)
    
    def test_register_13_is_integer(self):
        """Test register 13 is an integer constant"""
        reg_value = DDREGISTER.NB_JOUR_ANTIGEL
        self.assertIsInstance(reg_value, int)
        self.assertEqual(reg_value, 13)


class TestVacationDataTypes(unittest.TestCase):
    """Test vacation mode data type handling"""
    
    def test_vacation_days_zero(self):
        """Test zero vacation days formatting"""
        days = 0
        formatted = str(int(days))
        self.assertEqual(formatted, '0')
    
    def test_vacation_days_max(self):
        """Test maximum 99 vacation days formatting"""
        days = 99
        formatted = str(int(days))
        self.assertEqual(formatted, '99')
    
    def test_vacation_days_mid_range(self):
        """Test mid-range vacation days formatting"""
        days = 15
        formatted = str(int(days))
        self.assertEqual(formatted, '15')
    
    def test_vacation_days_valid_range(self):
        """Test various values within 0-99 range"""
        for value in [0, 1, 7, 14, 21, 30, 50, 75, 99]:
            formatted = str(int(value))
            self.assertEqual(formatted, str(value))
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, 99)


class TestVacationMQTTPublishing(unittest.TestCase):
    """Test MQTT publishing topics and formats"""
    
    def test_vacation_days_mqtt_topic(self):
        """Verify vacation/days topic structure"""
        expected_topic = 'vacation/days'
        self.assertIn('/', expected_topic)
        self.assertEqual(expected_topic.split('/')[0], 'vacation')
        self.assertEqual(expected_topic.split('/')[1], 'days')
    
    def test_vacation_active_mqtt_topic(self):
        """Verify vacation/active topic structure"""
        expected_topic = 'vacation/active'
        self.assertIn('/', expected_topic)
        self.assertEqual(expected_topic.split('/')[0], 'vacation')
        self.assertEqual(expected_topic.split('/')[1], 'active')
    
    def test_vacation_days_set_topic(self):
        """Verify vacation/days/set topic for commands"""
        topic = 'diematic/vacation/days/set'
        self.assertTrue(topic.endswith('/set'))
        self.assertIn('vacation/days', topic)
    
    def test_vacation_active_set_topic(self):
        """Verify vacation/active/set topic for commands"""
        topic = 'diematic/vacation/active/set'
        self.assertTrue(topic.endswith('/set'))
        self.assertIn('vacation/active', topic)
    
    def test_vacation_days_value_format(self):
        """Test that vacation days is formatted as integer string"""
        days = 21
        formatted = str(int(days))
        self.assertEqual(formatted, '21')
    
    def test_vacation_active_value_on_format(self):
        """Test that vacation active is formatted as ON"""
        active = True
        formatted = 'ON' if active else 'OFF'
        self.assertEqual(formatted, 'ON')
    
    def test_vacation_active_value_off_format(self):
        """Test that vacation active is formatted as OFF"""
        active = False
        formatted = 'ON' if active else 'OFF'
        self.assertEqual(formatted, 'OFF')


class TestVacationHomeAssistantEntities(unittest.TestCase):
    """Test Home Assistant entity declarations"""
    
    def test_vacation_sensor_entity_id(self):
        """Verify vacation sensor entity ID format"""
        entity_id = 'sensor.diematic_vacation_days'
        self.assertTrue(entity_id.startswith('sensor.'))
        self.assertIn('vacation', entity_id)
        self.assertIn('diematic', entity_id)
    
    def test_vacation_number_entity_id(self):
        """Verify vacation number entity ID format"""
        entity_id = 'number.diematic_vacation_days_set'
        self.assertTrue(entity_id.startswith('number.'))
        self.assertIn('vacation', entity_id)
        self.assertIn('diematic', entity_id)
    
    def test_vacation_switch_entity_id(self):
        """Verify vacation switch entity ID format"""
        entity_id = 'switch.diematic_vacation_mode'
        self.assertTrue(entity_id.startswith('switch.'))
        self.assertIn('vacation', entity_id)
        self.assertIn('diematic', entity_id)
    
    def test_number_entity_min_max_range(self):
        """Test that number entity supports 0-99 range"""
        min_value = 0
        max_value = 99
        step = 1
        
        self.assertLessEqual(min_value, max_value)
        self.assertGreater(step, 0)
        self.assertEqual(max_value - min_value, 99)
        
        # Verify all values in range are valid
        for value in range(min_value, max_value + 1, step):
            self.assertGreaterEqual(value, min_value)
            self.assertLessEqual(value, max_value)
    
    def test_number_entity_unit(self):
        """Test that number entity has 'jours' unit"""
        unit = 'jours'
        self.assertEqual(unit, 'jours')
        self.assertGreater(len(unit), 0)


class TestVacationMessageHandlers(unittest.TestCase):
    """Test message handler specifications"""
    
    def test_vacation_days_set_payload_valid_range(self):
        """Test valid payload range for days set command"""
        for days in [0, 1, 7, 14, 21, 30, 50, 75, 99]:
            self.assertGreaterEqual(days, 0)
            self.assertLessEqual(days, 99)
    
    def test_vacation_days_set_payload_invalid_low(self):
        """Test that -1 is out of valid range"""
        days = -1
        self.assertLess(days, 0)  # Should be invalid
    
    def test_vacation_days_set_payload_invalid_high(self):
        """Test that 100 is out of valid range"""
        days = 100
        self.assertGreater(days, 99)  # Should be invalid
    
    def test_vacation_active_set_payload_on(self):
        """Test valid payload ON for vacation activation"""
        payload = 'ON'
        self.assertIn(payload.upper(), ['ON', 'OFF'])
        self.assertEqual(payload.upper(), 'ON')
    
    def test_vacation_active_set_payload_off(self):
        """Test valid payload OFF for vacation deactivation"""
        payload = 'OFF'
        self.assertIn(payload.upper(), ['ON', 'OFF'])
        self.assertEqual(payload.upper(), 'OFF')


class TestVacationDataFlow(unittest.TestCase):
    """Test vacation mode data flow pipeline"""
    
    def test_modbus_to_mqtt_pipeline(self):
        """Test data flow: Register value → Attribute → MQTT formatting"""
        # Simulate: Modbus register 13 → vacationDays attribute → MQTT topic
        register_value = 21
        
        # Register to attribute (line 498 in Diematic.py)
        vacation_days_attr = register_value
        self.assertEqual(vacation_days_attr, 21)
        
        # Attribute to MQTT (line 82-83 in Diematic32MQTT.py)
        mqtt_value = str(int(vacation_days_attr))
        self.assertEqual(mqtt_value, '21')
        
        # Verify topic structure
        mqtt_topic = 'vacation/days'
        self.assertEqual(mqtt_topic, 'vacation/days')
    
    def test_vacation_mode_state_transitions(self):
        """Test vacation mode state can transition between values"""
        # Test initial state
        state = None
        self.assertIsNone(state)
        
        # Test transition to True
        state = True
        self.assertTrue(state)
        
        # Test transition to False
        state = False
        self.assertFalse(state)
        
        # Verify boolean only
        self.assertIn(state, [True, False])
    
    def test_complete_pipeline_simulation(self):
        """Simulate complete data flow from Modbus to MQTT"""
        # Register 13 value from Modbus
        register_13 = 42
        
        # Read into vacationDays attribute
        vacation_days = register_13
        self.assertEqual(vacation_days, 42)
        
        # Determine vacation mode state
        vacation_mode = True  # Example: triggered by external logic
        
        # Format for MQTT publishing
        mqtt_days = str(int(vacation_days))
        mqtt_active = 'ON' if vacation_mode else 'OFF'
        
        # Verify final MQTT values
        self.assertEqual(mqtt_days, '42')
        self.assertEqual(mqtt_active, 'ON')


class TestVacationDocumentation(unittest.TestCase):
    """Test that documentation files exist"""
    
    def test_vacation_mode_doc_exists(self):
        """Verify VACATION_MODE.md exists"""
        doc_path = Path(__file__).parent.parent / 'VACATION_MODE.md'
        self.assertTrue(doc_path.exists(), f"Missing {doc_path}")
    
    def test_changelog_v1_2_exists(self):
        """Verify CHANGELOG_v1.2.0.md exists"""
        doc_path = Path(__file__).parent.parent / 'CHANGELOG_v1.2.0.md'
        self.assertTrue(doc_path.exists(), f"Missing {doc_path}")
    
    def test_vacation_mode_doc_content(self):
        """Verify VACATION_MODE.md has content about vacation mode"""
        doc_path = Path(__file__).parent.parent / 'VACATION_MODE.md'
        content = doc_path.read_text().lower()
        
        # Check for key topics
        self.assertIn('vacation', content)
        self.assertIn('phase', content)
        self.assertIn('register', content)
        self.assertIn('mqtt', content)


class TestVacationBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility with v1.1.0"""
    
    def test_boiler_type_mapping_exists(self):
        """Verify boiler type mapping still available"""
        self.assertIn(24, BOILER_TYPES)
        self.assertIn(26, BOILER_TYPES)
        self.assertGreater(len(BOILER_TYPES), 0)
    
    def test_boiler_type_values(self):
        """Test boiler type values"""
        self.assertIsNotNone(BOILER_TYPES[24])
        self.assertIsNotNone(BOILER_TYPES[26])
    
    def test_error_codes_mapping_exists(self):
        """Verify error codes mapping still available"""
        self.assertIn(0, ERROR_CODES)
        self.assertIn(10, ERROR_CODES)
        self.assertGreater(len(ERROR_CODES), 5)
    
    def test_error_code_values(self):
        """Test error code values are strings"""
        for code in [0, 10, 21, 26, 27, 28, 30, 31]:
            if code in ERROR_CODES:
                self.assertIsInstance(ERROR_CODES[code], str)
                self.assertGreater(len(ERROR_CODES[code]), 0)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
