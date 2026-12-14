# 🤖 Diematic Solar - Automations Ready to Use

Copy-paste these automations into your Home Assistant `automations.yaml` file!

---

## 🚨 1. ERROR ALERT - Notify on Boiler Error

```yaml
automation:
  - id: diematic_error_alert
    alias: "🚨 Diematic - Boiler Error Alert"
    description: "Alert when boiler reports an error"
    trigger:
      platform: template
      value_template: "{{ states('sensor.diematic_alarm') not in ['OK', 'unknown', ''] }}"
    condition:
      - condition: template
        value_template: "{{ states('sensor.diematic_alarm') != 'OK' }}"
    action:
      - service: persistent_notification.create
        data_template:
          title: "⚠️ Boiler Error Detected"
          message: >
            **Error Code:** {{ states('sensor.diematic_alarm') }}
            **Description:** {{ state_attr('sensor.diematic_alarm', 'friendly_name') }}
            
            Please check your boiler and [reference the error codes guide](https://github.com/ploufe/Diematic_solar/blob/main/docs/technical/ERROR_CODES_GUIDE.md)
          notification_id: "diematic_error"
      - service: logbook.log
        data_template:
          name: "Boiler Error"
          message: "{{ states('sensor.diematic_alarm') }}"
```

---

## ☀️ 2. SOLAR ALERT - High Solar Production

```yaml
automation:
  - id: diematic_solar_high
    alias: "☀️ Diematic - High Solar Output"
    description: "Notify when solar production is high"
    trigger:
      entity_id: sensor.solar_power
      platform: numeric_state
      above: 5  # kW - Adjust as needed
    action:
      - service: persistent_notification.create
        data_template:
          title: "☀️ High Solar Production"
          message: |
            Current solar power: **{{ states('sensor.solar_power') }}kW**
            Solar boiler temp: **{{ states('sensor.solar_boiler_temp') }}°C**
            Solar sensor temp: **{{ states('sensor.solar_temp') }}°C**
          notification_id: "solar_high"
```

---

## 🏖️ 3. VACATION MODE - Activation Alert

```yaml
automation:
  - id: diematic_vacation_on
    alias: "🏖️ Vacation Mode - Activated"
    description: "Alert when vacation mode is activated"
    trigger:
      entity_id: switch.diematic_vacation_mode
      platform: state
      to: "on"
    action:
      - service: persistent_notification.create
        data_template:
          title: "🏖️ Vacation Mode - ACTIVATED"
          message: |
            **Days configured:** {{ states('sensor.diematic_vacation_days') }} days
            
            Your boiler is now in vacation/frost-protection mode.
            All zones have been set to ANTIGEL (frost protection only).
            
            Boiler will maintain minimum temperature to prevent freezing.
          notification_id: "vacation_activated"
      - service: logbook.log
        data:
          name: "Vacation Mode"
          message: "Vacation mode activated"

  - id: diematic_vacation_off
    alias: "🏠 Vacation Mode - Deactivated"
    description: "Alert when vacation mode is deactivated"
    trigger:
      entity_id: switch.diematic_vacation_mode
      platform: state
      to: "off"
    action:
      - service: persistent_notification.create
        data_template:
          title: "🏠 Vacation Mode - DEACTIVATED"
          message: |
            Your boiler has returned to normal operation.
            Zone modes have been restored to previous settings.
            
            Heating/cooling will resume normally.
          notification_id: "vacation_deactivated"
      - service: logbook.log
        data:
          name: "Vacation Mode"
          message: "Vacation mode deactivated"
```

---

## 🌡️ 4. DAILY REPORT - Morning Boiler Status

```yaml
automation:
  - id: diematic_morning_report
    alias: "🌡️ Diematic - Morning Status Report"
    description: "Daily status report at 8 AM"
    trigger:
      platform: time
      at: "08:00:00"
    action:
      - service: persistent_notification.create
        data_template:
          title: "🌡️ Daily Boiler Report"
          message: |
            **📊 Current Status:**
            • Boiler: **{{ states('sensor.heater_status') }}**
            • Boiler Temp: **{{ states('sensor.boiler_temp') }}°C**
            • Outside Temp: **{{ states('sensor.outside_temp') }}°C**
            • Water Pressure: **{{ states('sensor.water_pressure') }} bar**
            
            **☀️ Solar System:**
            • Solar Power: **{{ states('sensor.solar_power') }}kW**
            • Solar Boiler: **{{ states('sensor.solar_boiler_temp') }}°C**
            • Solar Sensor: **{{ states('sensor.solar_temp') }}°C**
            
            **🔥 Zones:**
            • Zone A Temp: **{{ states('sensor.zone_a_temp') }}°C**
            • Zone A Mode: **{{ states('sensor.zone_a_mode') }}**
            
            **💧 Hot Water:**
            • ECS Temp: **{{ states('sensor.hot_water_temp') }}°C**
            • ECS Pump: **{{ 'ON' if states('binary_sensor.hot_water_pump') == 'on' else 'OFF' }}**
            
            **🏖️ Vacation:**
            • Days: **{{ states('sensor.diematic_vacation_days') }}**
          notification_id: "daily_report"
```

---

## 📉 5. TEMPERATURE ALERT - Below/Above Threshold

```yaml
automation:
  - id: diematic_boiler_too_cold
    alias: "❄️ Diematic - Boiler Too Cold"
    description: "Alert if boiler temp drops below threshold"
    trigger:
      entity_id: sensor.boiler_temp
      platform: numeric_state
      below: 20  # °C - Adjust as needed
    action:
      - service: persistent_notification.create
        data_template:
          title: "❄️ Boiler Temperature Low"
          message: |
            Boiler temperature has dropped to **{{ states('sensor.boiler_temp') }}°C**
            
            Check if heating is enabled or if there's a problem.
          notification_id: "boiler_cold"

  - id: diematic_boiler_too_hot
    alias: "🔥 Diematic - Boiler Too Hot"
    description: "Alert if boiler temp goes above threshold"
    trigger:
      entity_id: sensor.boiler_temp
      platform: numeric_state
      above: 90  # °C - Adjust as needed
    action:
      - service: persistent_notification.create
        data_template:
          title: "🔥 Boiler Temperature High"
          message: |
            Boiler temperature has risen to **{{ states('sensor.boiler_temp') }}°C**
            
            This may indicate a problem or unusual demand.
          notification_id: "boiler_hot"
```

---

## 💧 6. WATER PRESSURE ALERT

```yaml
automation:
  - id: diematic_low_pressure
    alias: "⚠️ Diematic - Low Water Pressure"
    description: "Alert if water pressure drops too low"
    trigger:
      entity_id: sensor.water_pressure
      platform: numeric_state
      below: 1.0  # bar - Typical minimum
    action:
      - service: persistent_notification.create
        data_template:
          title: "⚠️ Low Water Pressure"
          message: |
            Water pressure is **{{ states('sensor.water_pressure') }} bar**
            
            Normal operating pressure: 1.2-2.0 bar
            
            You may need to replenish the water in your heating system.
          notification_id: "low_pressure"
```

---

## ⏱️ 7. HOURLY MQTT PUBLISH - Keep MQTT Values Fresh

```yaml
automation:
  - id: diematic_hourly_refresh
    alias: "⏱️ Diematic - Hourly MQTT Refresh"
    description: "Re-publish key values to MQTT hourly"
    trigger:
      platform: time_pattern
      hours: "/1"  # Every hour
    action:
      - service: mqtt.publish
        data_template:
          topic: "diematic/status"
          payload: "{{ states('sensor.heater_status') }}"
          retain: true
      - service: mqtt.publish
        data_template:
          topic: "diematic/temp"
          payload: "{{ states('sensor.boiler_temp') }}"
          retain: true
      - service: mqtt.publish
        data_template:
          topic: "diematic/solar/power"
          payload: "{{ states('sensor.solar_power') }}"
          retain: true
      - service: logbook.log
        data:
          name: "MQTT Refresh"
          message: "Hourly MQTT values refreshed"
```

---

## 🌙 8. NIGHT MODE - Reduce Activity After 22:00

```yaml
automation:
  - id: diematic_night_summary
    alias: "🌙 Diematic - Night Summary (22:00)"
    description: "Summarize boiler activity before bedtime"
    trigger:
      platform: time
      at: "22:00:00"
    action:
      - service: persistent_notification.create
        data_template:
          title: "🌙 Evening Summary"
          message: |
            **Boiler Status:** {{ states('sensor.heater_status') }}
            **Final Temp:** {{ states('sensor.boiler_temp') }}°C
            **Mode:** {{ states('sensor.zone_a_mode') }}
            
            Your boiler is set for the night.
            All systems nominal. Sleep well! 😴
          notification_id: "night_summary"
```

---

## 🔄 9. BOOT - Verify Connection on Startup

```yaml
automation:
  - id: diematic_startup_check
    alias: "🔄 Diematic - Startup Connection Check"
    description: "Verify boiler connection after Home Assistant restart"
    trigger:
      platform: event
      event_type: homeassistant_started
    action:
      - wait_template: "{{ states('sensor.heater_status') != 'unknown' }}"
        timeout: "00:05:00"
        continue_on_timeout: true
      - service: persistent_notification.create
        data_template:
          title: "🔄 Diematic Startup Check"
          message: |
            {% if states('sensor.heater_status') != 'unknown' %}
              ✅ **Connected** - Boiler is responding
              Status: {{ states('sensor.heater_status') }}
            {% else %}
              ❌ **Timeout** - Boiler connection check failed
              Please verify your Modbus connection
            {% endif %}
          notification_id: "startup_check"
```

---

## 📊 10. MONTHLY ENERGY LOG - Track Usage

```yaml
automation:
  - id: diematic_monthly_log
    alias: "📊 Diematic - Monthly Log"
    description: "Log monthly statistics"
    trigger:
      platform: time
      at: "23:59:00"
      days: "1"  # Last day of month
    action:
      - service: logbook.log
        data_template:
          name: "Monthly Summary"
          message: |
            Boiler Status: {{ states('sensor.heater_status') }}
            Average Temp: {{ (states('sensor.boiler_temp') | float(0)) }}°C
            Solar Power: {{ states('sensor.solar_power') }}kW
            Vacation Days Configured: {{ states('sensor.diematic_vacation_days') }}
```

---

## 🛠️ INSTALLATION INSTRUCTIONS

1. **Open Home Assistant:**
   - Settings → Automations → Create Automation

2. **Copy-Paste YAML:**
   - Click "Edit in YAML"
   - Paste any automation above
   - Click "Save"

3. **OR Edit automations.yaml directly:**
   ```bash
   # SSH into Home Assistant
   vi /config/automations.yaml
   # Paste automations at the end
   # Restart Home Assistant
   ```

4. **Test Automation:**
   - Settings → Developer Tools → Automations
   - Find your automation
   - Click "Execute"

---

## 🎯 CUSTOMIZE FOR YOUR SETUP

Each automation has parameters you can adjust:

```yaml
# Change these values to match your preferences:
above: 5          # Solar alert threshold (kW)
below: 20         # Boiler cold threshold (°C)
above: 90         # Boiler hot threshold (°C)
below: 1.0        # Pressure alert threshold (bar)
at: "08:00:00"    # Time for scheduled automations
```

---

## 📝 NEXT AUTOMATIONS TO CREATE

Based on your needs, consider adding:

- **Schedule-based heating** - Different temps for weekdays/weekends
- **Weather-based adjustments** - Heat more on cold forecast days
- **Energy price-based** - Heat during cheap electricity hours
- **Occupancy detection** - Adjust based on presence
- **Calendar sync** - Auto-vacation from Google Calendar

---

## 💡 TIPS

✅ Always test automations in Developer Tools first
✅ Use `notification_id` to prevent duplicate notifications
✅ Add `condition` to prevent false triggers
✅ Check logs if automation doesn't fire: Settings → System Logs
✅ Use templates `{{ }}` for dynamic values

---

**Happy automating! 🤖**

*Last Updated: December 14, 2024*
*Diematic Solar v1.2.0*
