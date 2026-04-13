package com.churn.prediction.domain.model

data class CustomerData(
    val tenure: Int? = null,
    val monthlyCharges: Double? = null,
    val totalCharges: Double? = null,
    val contract: ContractType? = null,
    val internetService: InternetServiceType? = null,
    val paymentMethod: PaymentMethodType? = null,
    val gender: String? = null,
    val seniorCitizen: Boolean? = null,
    val partner: Boolean? = null,
    val dependents: Boolean? = null,
    val phoneService: Boolean? = null,
    val onlineSecurity: String? = null,
    val techSupport: String? = null,
    val streamingTv: String? = null,
    val paperlessBilling: Boolean? = null,
)

enum class ContractType(val apiValue: String) {
    MONTH_TO_MONTH("Month-to-month"),
    ONE_YEAR("One year"),
    TWO_YEAR("Two year");
}

enum class InternetServiceType(val apiValue: String) {
    DSL("DSL"),
    FIBER_OPTIC("Fiber optic"),
    NONE("No");
}

enum class PaymentMethodType(val apiValue: String) {
    ELECTRONIC_CHECK("Electronic check"),
    MAILED_CHECK("Mailed check"),
    BANK_TRANSFER("Bank transfer (automatic)"),
    CREDIT_CARD("Credit card (automatic)");
}
