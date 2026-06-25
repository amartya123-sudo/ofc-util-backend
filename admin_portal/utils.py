def generate_firm_code(gst_number):

    code = f"SK{gst_number[7:11]}"

    return code.upper()