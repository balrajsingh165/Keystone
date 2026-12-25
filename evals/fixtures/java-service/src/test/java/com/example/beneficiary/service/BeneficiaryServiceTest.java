package com.example.beneficiary.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.when;

import com.example.beneficiary.entity.Beneficiary;
import com.example.beneficiary.repository.BeneficiaryRepository;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class BeneficiaryServiceTest {

    @Mock
    private BeneficiaryRepository beneficiaryRepository;

    @InjectMocks
    private BeneficiaryService service;

    @Test
    void labelsBeneficiaryWithNicknameAndName() {
        when(beneficiaryRepository.findByCustomerRef("CUST-0001"))
                .thenReturn(List.of(new Beneficiary("CUST-0001", "Sample Payee One", " rent ")));

        assertThat(service.listBeneficiaries("CUST-0001")).containsExactly("RENT - Sample Payee One");
    }
}
