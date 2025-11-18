"""
Comprehensive India Location Database for Monsoon Forecasting
Covers all Indian states and major agricultural districts
"""

LOCATION_HIERARCHY = {
    "India": {
        "states": {
            # Southern India
            "Kerala": {
                "cities": [
                    {"name": "Thiruvananthapuram", "lat": 8.5241, "lon": 76.9366},
                    {"name": "Kochi", "lat": 9.9312, "lon": 76.2673},
                    {"name": "Kozhikode", "lat": 11.2588, "lon": 75.7804},
                    {"name": "Thrissur", "lat": 10.5276, "lon": 76.2144},
                    {"name": "Palakkad", "lat": 10.7867, "lon": 76.6548}
                ]
            },
            "Karnataka": {
                "cities": [
                    {"name": "Bangalore", "lat": 12.9716, "lon": 77.5946},
                    {"name": "Mysore", "lat": 12.2958, "lon": 76.6394},
                    {"name": "Hubli", "lat": 15.3647, "lon": 75.1240},
                    {"name": "Belgaum", "lat": 15.8497, "lon": 74.4977},
                    {"name": "Mangalore", "lat": 12.9141, "lon": 74.8560}
                ]
            },
            "Tamil Nadu": {
                "cities": [
                    {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
                    {"name": "Coimbatore", "lat": 11.0168, "lon": 76.9558},
                    {"name": "Madurai", "lat": 9.9252, "lon": 78.1198},
                    {"name": "Salem", "lat": 11.6643, "lon": 78.1460},
                    {"name": "Tiruchirappalli", "lat": 10.7905, "lon": 78.7047}
                ]
            },
            "Andhra Pradesh": {
                "cities": [
                    {"name": "Visakhapatnam", "lat": 17.6868, "lon": 83.2185},
                    {"name": "Vijayawada", "lat": 16.5062, "lon": 80.6480},
                    {"name": "Guntur", "lat": 16.3067, "lon": 80.4365},
                    {"name": "Tirupati", "lat": 13.6288, "lon": 79.4192},
                    {"name": "Kakinada", "lat": 16.9891, "lon": 82.2475}
                ]
            },
            "Telangana": {
                "cities": [
                    {"name": "Hyderabad", "lat": 17.3850, "lon": 78.4867},
                    {"name": "Warangal", "lat": 17.9689, "lon": 79.5941},
                    {"name": "Nizamabad", "lat": 18.6725, "lon": 78.0941},
                    {"name": "Khammam", "lat": 17.2473, "lon": 80.1514},
                    {"name": "Karimnagar", "lat": 18.4386, "lon": 79.1288}
                ]
            },
            # Western India
            "Maharashtra": {
                "cities": [
                    {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
                    {"name": "Pune", "lat": 18.5204, "lon": 73.8567},
                    {"name": "Nagpur", "lat": 21.1458, "lon": 79.0882},
                    {"name": "Nashik", "lat": 20.0059, "lon": 73.7910},
                    {"name": "Aurangabad", "lat": 19.8762, "lon": 75.3433}
                ]
            },
            "Gujarat": {
                "cities": [
                    {"name": "Ahmedabad", "lat": 23.0225, "lon": 72.5714},
                    {"name": "Surat", "lat": 21.1702, "lon": 72.8311},
                    {"name": "Vadodara", "lat": 22.3072, "lon": 73.1812},
                    {"name": "Rajkot", "lat": 22.3039, "lon": 70.8022},
                    {"name": "Bhavnagar", "lat": 21.7645, "lon": 72.1519}
                ]
            },
            "Rajasthan": {
                "cities": [
                    {"name": "Jaipur", "lat": 26.9124, "lon": 75.7873},
                    {"name": "Jodhpur", "lat": 26.2389, "lon": 73.0243},
                    {"name": "Udaipur", "lat": 24.5854, "lon": 73.7125},
                    {"name": "Kota", "lat": 25.2138, "lon": 75.8648},
                    {"name": "Bikaner", "lat": 28.0229, "lon": 73.3119}
                ]
            },
            "Goa": {
                "cities": [
                    {"name": "Panaji", "lat": 15.4909, "lon": 73.8278},
                    {"name": "Vasco da Gama", "lat": 15.3860, "lon": 73.8440},
                    {"name": "Margao", "lat": 15.2710, "lon": 73.9582}
                ]
            },
            # Northern India
            "Delhi": {
                "cities": [
                    {"name": "New Delhi", "lat": 28.6139, "lon": 77.2090}
                ]
            },
            "Uttar Pradesh": {
                "cities": [
                    {"name": "Lucknow", "lat": 26.8467, "lon": 80.9462},
                    {"name": "Kanpur", "lat": 26.4499, "lon": 80.3319},
                    {"name": "Varanasi", "lat": 25.3176, "lon": 82.9739},
                    {"name": "Agra", "lat": 27.1767, "lon": 78.0081},
                    {"name": "Allahabad", "lat": 25.4358, "lon": 81.8463}
                ]
            },
            "Punjab": {
                "cities": [
                    {"name": "Chandigarh", "lat": 30.7333, "lon": 76.7794},
                    {"name": "Ludhiana", "lat": 30.9010, "lon": 75.8573},
                    {"name": "Amritsar", "lat": 31.6340, "lon": 74.8723},
                    {"name": "Jalandhar", "lat": 31.3260, "lon": 75.5762},
                    {"name": "Patiala", "lat": 30.3398, "lon": 76.3869}
                ]
            },
            "Haryana": {
                "cities": [
                    {"name": "Gurgaon", "lat": 28.4595, "lon": 77.0266},
                    {"name": "Faridabad", "lat": 28.4089, "lon": 77.3178},
                    {"name": "Panipat", "lat": 29.3909, "lon": 76.9635},
                    {"name": "Ambala", "lat": 30.3782, "lon": 76.7767},
                    {"name": "Rohtak", "lat": 28.8955, "lon": 76.6066}
                ]
            },
            "Himachal Pradesh": {
                "cities": [
                    {"name": "Shimla", "lat": 31.1048, "lon": 77.1734},
                    {"name": "Dharamshala", "lat": 32.2190, "lon": 76.3234},
                    {"name": "Manali", "lat": 32.2396, "lon": 77.1887},
                    {"name": "Solan", "lat": 30.9045, "lon": 77.0963}
                ]
            },
            "Uttarakhand": {
                "cities": [
                    {"name": "Dehradun", "lat": 30.3165, "lon": 78.0322},
                    {"name": "Haridwar", "lat": 29.9457, "lon": 78.1642},
                    {"name": "Roorkee", "lat": 29.8543, "lon": 77.8880},
                    {"name": "Haldwani", "lat": 29.2183, "lon": 79.5132}
                ]
            },
            "Jammu and Kashmir": {
                "cities": [
                    {"name": "Srinagar", "lat": 34.0837, "lon": 74.7973},
                    {"name": "Jammu", "lat": 32.7266, "lon": 74.8570},
                    {"name": "Leh", "lat": 34.1526, "lon": 77.5771}
                ]
            },
            # Eastern India
            "West Bengal": {
                "cities": [
                    {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639},
                    {"name": "Howrah", "lat": 22.5958, "lon": 88.2636},
                    {"name": "Durgapur", "lat": 23.5204, "lon": 87.3119},
                    {"name": "Siliguri", "lat": 26.7271, "lon": 88.3953},
                    {"name": "Asansol", "lat": 23.6739, "lon": 86.9524}
                ]
            },
            "Odisha": {
                "cities": [
                    {"name": "Bhubaneswar", "lat": 20.2961, "lon": 85.8245},
                    {"name": "Cuttack", "lat": 20.4625, "lon": 85.8820},
                    {"name": "Rourkela", "lat": 22.2604, "lon": 84.8536},
                    {"name": "Sambalpur", "lat": 21.4704, "lon": 83.9701},
                    {"name": "Puri", "lat": 19.8135, "lon": 85.8312}
                ]
            },
            "Bihar": {
                "cities": [
                    {"name": "Patna", "lat": 25.5941, "lon": 85.1376},
                    {"name": "Gaya", "lat": 24.7955, "lon": 84.9994},
                    {"name": "Bhagalpur", "lat": 25.2445, "lon": 86.9718},
                    {"name": "Muzaffarpur", "lat": 26.1209, "lon": 85.3647},
                    {"name": "Darbhanga", "lat": 26.1522, "lon": 85.8970}
                ]
            },
            "Jharkhand": {
                "cities": [
                    {"name": "Ranchi", "lat": 23.3441, "lon": 85.3096},
                    {"name": "Jamshedpur", "lat": 22.8046, "lon": 86.2029},
                    {"name": "Dhanbad", "lat": 23.7957, "lon": 86.4304},
                    {"name": "Bokaro", "lat": 23.6693, "lon": 86.1511},
                    {"name": "Hazaribagh", "lat": 23.9923, "lon": 85.3616}
                ]
            },
            "Assam": {
                "cities": [
                    {"name": "Guwahati", "lat": 26.1445, "lon": 91.7362},
                    {"name": "Silchar", "lat": 24.8333, "lon": 92.7789},
                    {"name": "Dibrugarh", "lat": 27.4728, "lon": 94.9120},
                    {"name": "Jorhat", "lat": 26.7575, "lon": 94.2030}
                ]
            },
            "North Eastern States": {
                "cities": [
                    {"name": "Imphal (Manipur)", "lat": 24.8170, "lon": 93.9368},
                    {"name": "Shillong (Meghalaya)", "lat": 25.5788, "lon": 91.8933},
                    {"name": "Aizawl (Mizoram)", "lat": 23.7271, "lon": 92.7176},
                    {"name": "Kohima (Nagaland)", "lat": 25.6751, "lon": 94.1086},
                    {"name": "Agartala (Tripura)", "lat": 23.8315, "lon": 91.2868}
                ]
            }
        }
    }
}

# Major Agricultural Regions in India
POPULAR_AGRICULTURAL_REGIONS = [
    {"name": "Punjab Wheat Belt", "state": "Punjab", "lat": 31.1471, "lon": 75.3412, "crops": "Wheat, Rice"},
    {"name": "Konkan Rice Region", "state": "Maharashtra", "lat": 18.4433, "lon": 72.8354, "crops": "Rice, Coconut"},
    {"name": "Godavari Delta", "state": "Andhra Pradesh", "lat": 16.5721, "lon": 81.0020, "crops": "Rice, Sugarcane"},
    {"name": "Malabar Coast", "state": "Kerala", "lat": 11.2588, "lon": 75.7804, "crops": "Rubber, Spices"},
    {"name": "Ganges Basin", "state": "Uttar Pradesh", "lat": 26.8467, "lon": 80.9462, "crops": "Wheat, Rice, Sugarcane"},
    {"name": "Brahmaputra Valley", "state": "Assam", "lat": 26.1445, "lon": 91.7362, "crops": "Tea, Rice"},
    {"name": "Deccan Plateau", "state": "Karnataka", "lat": 15.3173, "lon": 75.7139, "crops": "Cotton, Groundnut"},
    {"name": "Chhattisgarh Plains", "state": "Chhattisgarh", "lat": 21.2787, "lon": 81.8661, "crops": "Rice, Pulses"}
]

def get_countries():
    """Get list of available countries"""
    return list(LOCATION_HIERARCHY.keys())

def get_states(country):
    """Get states for a country"""
    return list(LOCATION_HIERARCHY.get(country, {}).get("states", {}).keys())

def get_cities(country, state):
    """Get cities for a state"""
    return LOCATION_HIERARCHY.get(country, {}).get("states", {}).get(state, {}).get("cities", [])

def get_popular_regions():
    """Get popular agricultural regions"""
    return POPULAR_AGRICULTURAL_REGIONS