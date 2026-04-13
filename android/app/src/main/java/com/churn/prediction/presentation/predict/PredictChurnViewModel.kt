package com.churn.prediction.presentation.predict

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.churn.prediction.domain.model.ContractType
import com.churn.prediction.domain.model.CustomerData
import com.churn.prediction.domain.model.InternetServiceType
import com.churn.prediction.domain.model.PaymentMethodType
import com.churn.prediction.domain.usecase.PredictChurnUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class PredictChurnViewModel @Inject constructor(
    private val predictChurnUseCase: PredictChurnUseCase,
) : ViewModel() {

    private val _uiState = MutableStateFlow(PredictChurnUiState())
    val uiState: StateFlow<PredictChurnUiState> = _uiState.asStateFlow()

    fun onTenureChange(value: String) {
        _uiState.update { it.copy(tenure = value.filter { c -> c.isDigit() }) }
    }

    fun onMonthlyChargesChange(value: String) {
        _uiState.update { it.copy(monthlyCharges = value) }
    }

    fun onTotalChargesChange(value: String) {
        _uiState.update { it.copy(totalCharges = value) }
    }

    fun onContractChange(index: Int) {
        _uiState.update { it.copy(selectedContract = index) }
    }

    fun onInternetServiceChange(index: Int) {
        _uiState.update { it.copy(selectedInternetService = index) }
    }

    fun onPaymentMethodChange(index: Int) {
        _uiState.update { it.copy(selectedPaymentMethod = index) }
    }

    fun onSeniorCitizenChange(value: Boolean) {
        _uiState.update { it.copy(seniorCitizen = value) }
    }

    fun onPartnerChange(value: Boolean) {
        _uiState.update { it.copy(partner = value) }
    }

    fun onDependentsChange(value: Boolean) {
        _uiState.update { it.copy(dependents = value) }
    }

    fun onPhoneServiceChange(value: Boolean) {
        _uiState.update { it.copy(phoneService = value) }
    }

    fun onPaperlessBillingChange(value: Boolean) {
        _uiState.update { it.copy(paperlessBilling = value) }
    }

    fun clearPrediction() {
        _uiState.update { it.copy(prediction = null, error = null) }
    }

    fun predict() {
        val state = _uiState.value

        val customerData = CustomerData(
            tenure = state.tenure.toIntOrNull(),
            monthlyCharges = state.monthlyCharges.toDoubleOrNull(),
            totalCharges = state.totalCharges.toDoubleOrNull(),
            contract = ContractType.entries.getOrNull(state.selectedContract),
            internetService = InternetServiceType.entries.getOrNull(state.selectedInternetService),
            paymentMethod = PaymentMethodType.entries.getOrNull(state.selectedPaymentMethod),
            seniorCitizen = state.seniorCitizen,
            partner = state.partner,
            dependents = state.dependents,
            phoneService = state.phoneService,
            paperlessBilling = state.paperlessBilling,
        )

        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null, prediction = null) }

            predictChurnUseCase(customerData)
                .onSuccess { prediction ->
                    _uiState.update { it.copy(isLoading = false, prediction = prediction) }
                }
                .onFailure { throwable ->
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            error = throwable.message ?: "Prediction failed",
                        )
                    }
                }
        }
    }
}
